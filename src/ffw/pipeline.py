from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
import gzip
import json
import shutil
import os
from typing import Any

from .archive import rebuild_catalog
from .audit import AttemptJournal, safe_message
from .card_resolution import ScryfallCardResolver, resolve_archive_card_names
from .config import PIPELINE_VERSION, PROMPT_VERSION, TRANSCRIPTION_PROMPT_VERSION, SCHEMA_VERSION, Settings
from .interfaces import AudioDownloader, AudioProcessor, Extractor, FeedSource, Transcriber
from .mocks import MockAudioProcessor, MockDownloader, MockExtractor, MockFeedSource, MockTranscriber
from .models import EpisodeCandidate, PipelineResult, SelectionReport, TERMINAL_STATES, utc_now
from .production import production_adapters
from .rendering import render_episode_markdown
from .reviews import review_file_path
from .state import JsonStateStore
from .utils import atomic_write_json, atomic_write_text, episode_slug, load_json, recommendation_key, seconds_to_timestamp, stable_pick_id
from .verification import GeminiPickVerifier
from .review_issues import collect_review_issues, published_version_regression
from .extraction_quality import assess_extraction_quality, classify_issue_severity
from .validation import target_issues, validate_archive
from .recovery import renew_provider_outage

PERMANENT_PROVIDER_ERROR_PATTERNS = (
    "401",
    "403",
    "api key",
    "invalid api",
    "invalid_argument",
    "not_found",
    "permission_denied",
    "response_json_schema",
    "response_schema",
    "unauthenticated",
    "unsupported model",
)

def compare_episode_summaries(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    """Produce a compact, deterministic audit report for a forced reprocessing run."""
    before_picks = before.get("recommendations", [])
    after_picks = after.get("recommendations", [])
    before_by_card = {str(pick.get("card", "")).casefold(): pick for pick in before_picks if pick.get("card")}
    after_by_card = {str(pick.get("card", "")).casefold(): pick for pick in after_picks if pick.get("card")}
    shared = sorted(before_by_card.keys() & after_by_card.keys())
    changed = []
    for key in shared:
        old = before_by_card[key]
        new = after_by_card[key]
        fields = [
            field for field in ("printing", "foil", "hosts", "recommendation", "start_seconds", "review_status", "review_reason")
            if old.get(field) != new.get(field)
        ]
        if fields:
            changed.append({"card": new.get("card"), "fields": fields})
    return {
        "episode_guid": after.get("episode", {}).get("guid") or before.get("episode", {}).get("guid"),
        "before_pick_count": len(before_picks),
        "after_pick_count": len(after_picks),
        "added_cards": [after_by_card[key].get("card") for key in sorted(after_by_card.keys() - before_by_card.keys())],
        "removed_cards": [before_by_card[key].get("card") for key in sorted(before_by_card.keys() - after_by_card.keys())],
        "changed_picks": changed,
        "before_status": before.get("processing", {}).get("status"),
        "after_status": after.get("processing", {}).get("status"),
    }

TRANSIENT_ERROR_PATTERNS = (
    "408",
    "429",
    "500",
    "502",
    "503",
    "504",
    "connection reset",
    "deadline_exceeded",
    "rate limit",
    "resource_exhausted",
    "server disconnected",
    "temporarily unavailable",
    "timed out",
    "timeout",
    "incomplete chunked read",
    "peer closed connection",
    "remoteprotocolerror",
)

EPISODE_ERROR_PATTERNS = (
    "audio exceeds",
    "downloaded audio was empty",
    "ffmpeg failed",
    "unexpected audio content type",
)

ZERO_PICK_REPROCESS_REVIEW = (
    "Forced reprocessing omitted published recommendations or changed their known printing identities or host attribution; "
    "the previous recommendations were retained for review."
)


def classify_failure(message: str) -> tuple[str, bool, bool]:
    """Return (category, retryable, provider_wide) for durable scheduling state."""
    normalized = message.lower()
    if any(pattern in normalized for pattern in (
        "manual review required", "replacement transcript has missing segments",
        "transcript timing repair has no matching audio chunk", "reusable transcript",
        "timing repair budget must be",
    )):
        return "manual_intervention", False, False
    if "timing repair progress saved" in normalized or (
        "split recovery call budget exhausted" in normalized and "retry resumes saved" in normalized
    ):
        return "repair_progress_saved", True, False
    if "shared capacity stop" in normalized:
        return "capacity_deferred", True, True
    if any(pattern in normalized for pattern in PERMANENT_PROVIDER_ERROR_PATTERNS):
        return "provider_configuration", False, True
    if any(pattern in normalized for pattern in EPISODE_ERROR_PATTERNS):
        return "episode_input", False, False
    if any(pattern in normalized for pattern in TRANSIENT_ERROR_PATTERNS):
        return "transient_provider", True, True
    if "malformed json" in normalized or "jsondecodeerror" in normalized or "max_tokens" in normalized:
        return "transient_model_output", True, False
    # Unknown model/output failures receive bounded retries, then quarantine.
    return "unknown", True, False


def _parse_timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


class Pipeline:
    def __init__(
        self,
        settings: Settings,
        feed: FeedSource,
        downloader: AudioDownloader,
        audio: AudioProcessor,
        transcriber: Transcriber,
        extractor: Extractor,
        state: JsonStateStore,
        card_resolver: ScryfallCardResolver | None = None,
        pick_verifier: GeminiPickVerifier | None = None,
    ) -> None:
        self.settings = settings
        self.feed = feed
        self.downloader = downloader
        self.audio = audio
        self.transcriber = transcriber
        self.extractor = extractor
        self.state = state
        self.card_resolver = card_resolver
        self.pick_verifier = pick_verifier
        self.last_selection = SelectionReport(policy="backfill")

    @classmethod
    def mock(cls, settings: Settings) -> "Pipeline":
        return cls(
            settings=settings,
            feed=MockFeedSource(),
            downloader=MockDownloader(),
            audio=MockAudioProcessor(),
            transcriber=MockTranscriber(),
            extractor=MockExtractor(),
            state=JsonStateStore(settings.state_file),
        )

    @classmethod
    def from_settings(cls, settings: Settings) -> "Pipeline":
        if settings.mode == "mock":
            return cls.mock(settings)
        if settings.mode != "live":
            raise ValueError("FFW_MODE must be 'mock' or 'live'.")
        if settings.ai_provider == "gemini":
            if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
                raise RuntimeError("GEMINI_API_KEY is required before a Gemini live pipeline run can start.")
        elif settings.ai_provider == "openai":
            if not os.getenv("OPENAI_API_KEY"):
                raise RuntimeError("OPENAI_API_KEY is required before an OpenAI live pipeline run can start.")
        else:
            raise ValueError("FFW_AI_PROVIDER must be 'openai' or 'gemini'.")
        feed, downloader, audio, transcriber, extractor = production_adapters(settings)
        card_resolver = (
            ScryfallCardResolver(
                timeout_seconds=settings.card_resolution_timeout_seconds,
                ca_bundle=settings.card_resolution_ca_bundle,
            )
            if settings.card_resolution_enabled else None
        )
        pick_verifier = (
            GeminiPickVerifier(
                settings.extraction_model, settings.audio_chunk_seconds, card_resolver,
                max_picks=settings.targeted_verification_max_picks,
            )
            if settings.ai_provider == "gemini" and settings.targeted_verification_enabled and card_resolver is not None
            else None
        )
        return cls(
            settings, feed, downloader, audio, transcriber, extractor,
            JsonStateStore(settings.state_file), card_resolver, pick_verifier,
        )

    def run(
        self, *, force: bool = False, limit: int | None = None,
        force_guid: str | None = None, selection_policy: str | None = None,
        source_id: str | None = None,
    ) -> list[PipelineResult]:
        policy = selection_policy or ("exact_guid" if force_guid else "backfill")
        self._validate_live_scope(policy=policy, limit=limit, force_guid=force_guid)
        candidates = (
            self.feed.episodes_for(source_id)
            if source_id and hasattr(self.feed, "episodes_for")
            else self.feed.episodes()
        )
        self.last_selection = self.select_candidates(
            candidates,
            policy=policy,
            limit=limit,
            force_guid=force_guid,
            include_completed=force,
            source_id=source_id,
        )
        if self.last_selection.selected and self.settings.mode == "live" and (self.settings.archive_dir / "index.json").exists():
            issues = validate_archive(
                self.settings.archive_dir, self.settings.state_file, expected_production=True,
                reviews_dir=self.settings.root / "data" / "reviews",
            )
            errors = [issue for issue in issues if issue.severity == "error"]
            if errors:
                raise ValueError("Archive preflight failed before provider calls: " + "; ".join(f"{issue.code}: {issue.message}" for issue in errors[:5]))
        results: list[PipelineResult] = []
        for episode in self.last_selection.selected:
            # Check the shared gate before discovery, download, or incrementing
            # attempts. An already-known budget stop is a run deferral.
            if self.settings.mode == "live" and os.getenv("FFW_CAPACITY_PATH"):
                from .capacity import CapacityStopped, reserve
                try:
                    planned = {self.settings.transcription_model: 1, self.settings.extraction_model: 1}
                    prior = self.state.get(episode.guid) or {}
                    if not prior.get("attempt_count") and prior.get("status") not in TERMINAL_STATES:
                        # Fresh audio requires at least one call per chunk plus
                        # extraction; one leftover request cannot publish it.
                        chunks = max(1, ((episode.duration_seconds or 1) + self.settings.audio_chunk_seconds - 1) // self.settings.audio_chunk_seconds)
                        planned = {self.settings.transcription_model: chunks}
                        planned[self.settings.extraction_model] = planned.get(self.settings.extraction_model, 0) + 1
                    for model, minimum in planned.items():
                        reserve(model, check_only=True, minimum_requests=minimum)
                except CapacityStopped as exc:
                    self.last_selection.selected_mode = "capacity_deferred"
                    self.last_selection.capacity_reason = str(exc)
                    break
            self.state.discover(episode)
            existing = self.state.get(episode.guid) or {}
            result = self.process_episode(
                episode,
                force=force or policy == "exact_guid",
                retry_failed=(
                    policy == "failed_only"
                    or (policy == "retry_then_next" and existing.get("status") == "failed")
                ),
            )
            results.append(result)
            if self.settings.mode == "live" and result.status == "failed" and classify_failure(result.message)[2]:
                break
        if results:
            if self.card_resolver is not None:
                resolve_archive_card_names(
                    self.settings.archive_dir,
                    self.settings.root / "state" / "card-resolutions.json",
                    self.card_resolver,
                    limit=self.settings.card_resolution_batch_size,
                    production=self.settings.mode == "live",
                    reviews_dir=self.settings.root / "data" / "reviews",
                )
            rebuild_catalog(
                self.settings.archive_dir,
                production=self.settings.mode == "live",
                feed_name=self.settings.feed_name,
                repository_url=self.settings.repository_url,
                reviews_dir=self.settings.root / "data" / "reviews",
                resolutions_path=self.settings.root / "state" / "card-resolutions.json",
            )
        return results

    def select_candidates(
        self,
        candidates: list[EpisodeCandidate],
        *,
        policy: str,
        limit: int | None = None,
        force_guid: str | None = None,
        include_completed: bool = False,
        source_id: str | None = None,
    ) -> SelectionReport:
        if policy not in {"next", "backfill", "failed_only", "retry_then_next", "exact_guid"}:
            raise ValueError(f"Unsupported selection policy: {policy}")
        if source_id and source_id not in self.settings.enabled_sources:
            raise ValueError(f"Source {source_id!r} is not enabled.")
        filtered = [episode for episode in candidates if not source_id or episode.source_id == source_id]
        ordered_feed = sorted(filtered, key=lambda episode: (episode.published_at, episode.guid), reverse=True)
        ordered: list[EpisodeCandidate] = []
        seen_guids: set[str] = set()
        for episode in ordered_feed:
            if episode.guid not in seen_guids:
                ordered.append(episode)
                seen_guids.add(episode.guid)
        records = self.state.all()
        report = SelectionReport(policy=policy)
        if policy == "retry_then_next":
            release_cutoff = datetime.now(timezone.utc) - timedelta(days=7)
            for episode in ordered:
                published = _parse_timestamp(episode.published_at)
                status = (records.get(episode.guid) or {}).get("status")
                if status not in TERMINAL_STATES and status != "failed" and published and published >= release_cutoff:
                    report.selected = [episode]
                    report.selected_mode = "new_release"
                    report.eligible_found = 1
                    report.feed_entries_scanned = ordered.index(episode) + 1
                    return report
            fallback: EpisodeCandidate | None = None
            for episode in ordered:
                report.feed_entries_scanned += 1
                record = records.get(episode.guid)
                status = record.get("status") if record else None
                if status in TERMINAL_STATES:
                    report.completed_skipped += 1
                    continue
                if status == "failed":
                    error = renew_provider_outage(record.get("error"), record.get("updated_at"),
                        attempt=int(record.get("attempt_count", 0)), maximum=self.settings.max_episode_attempts) or {}
                    if (classify_failure(error.get("message", ""))[0] == "manual_intervention"
                            or not error.get("retryable", False)
                            or (int(record.get("attempt_count", 0)) >= self.settings.max_episode_attempts
                                and error.get("recovery_mode") != "periodic_provider")):
                        report.retry_exhausted += 1
                        continue
                    retry_at = _parse_timestamp(error.get("next_retry_at"))
                    if retry_at and retry_at > datetime.now(timezone.utc):
                        report.retry_deferred += 1
                        continue
                    report.selected = [episode]
                    report.selected_mode = "retry_failed"
                    report.eligible_found = 1
                    return report
                # Both scheduled runs share the same newest-to-oldest cursor.
                if fallback is None:
                    fallback = episode
            if fallback is not None:
                report.selected = [fallback]
                report.selected_mode = "next_fallback"
                report.eligible_found = 1
            return report
        eligible: list[EpisodeCandidate] = []
        for episode in ordered:
            report.feed_entries_scanned += 1
            record = records.get(episode.guid)
            status = record.get("status") if record else None
            if policy == "exact_guid":
                if episode.guid == force_guid:
                    eligible.append(episode)
                continue
            if not include_completed and status in TERMINAL_STATES:
                report.completed_skipped += 1
                continue
            if include_completed:
                eligible.append(episode)
                continue
            if policy == "failed_only":
                if status == "failed":
                    error = renew_provider_outage(record.get("error"), record.get("updated_at"),
                        attempt=int(record.get("attempt_count", 0)), maximum=self.settings.max_episode_attempts) or {}
                    if (classify_failure(error.get("message", ""))[0] == "manual_intervention"
                            or not error.get("retryable", False)
                            or (int(record.get("attempt_count", 0)) >= self.settings.max_episode_attempts
                                and error.get("recovery_mode") != "periodic_provider")):
                        report.retry_exhausted += 1
                        continue
                    retry_at = _parse_timestamp(error.get("next_retry_at"))
                    if retry_at and retry_at > datetime.now(timezone.utc):
                        report.retry_deferred += 1
                        continue
                    eligible.append(episode)
                    if limit is not None and len(eligible) >= limit:
                        break
                continue
            if status == "failed":
                report.failed_skipped += 1
                continue
            eligible.append(episode)
            desired = 1 if policy == "next" else limit
            if desired is not None and len(eligible) >= desired:
                break
        report.eligible_found = len(eligible)
        if policy == "next":
            report.selected = eligible[:1]
        elif policy == "exact_guid":
            report.selected = eligible[:1]
        else:
            report.selected = eligible if limit is None else eligible[:limit]
        if report.selected:
            report.selected_mode = "retry_failed" if policy == "failed_only" else policy
        return report

    def _validate_live_scope(self, *, policy: str, limit: int | None, force_guid: str | None) -> None:
        if policy == "exact_guid" and not force_guid:
            raise ValueError("Exact GUID selection requires --force-guid.")
        if self.settings.mode != "live" or policy in {"next", "retry_then_next", "exact_guid"}:
            return
        if limit is None:
            raise ValueError("Live runs require a positive --limit to avoid processing the full feed.")
        if limit < 1:
            raise ValueError("Live run --limit must be at least 1.")
        if limit > self.settings.max_live_batch:
            raise ValueError(f"Live run --limit cannot exceed {self.settings.max_live_batch}.")

    def process_episode(self, episode: EpisodeCandidate, *, force: bool = False, retry_failed: bool = False) -> PipelineResult:
        existing = self.state.get(episode.guid)
        journal = AttemptJournal(
            self.settings.state_file, episode, force=force, retry_failed=retry_failed,
            reuse_transcript=self.settings.reuse_transcripts,
            recover_hosts=os.getenv("FFW_RECOVER_HOSTS", "").lower() == "true",
            prior_status=(existing or {}).get("status"), prior_attempt_count=(existing or {}).get("attempt_count", 0),
            transcription_model=self.transcriber.model_name, extraction_model=self.extractor.model_name,
            chunk_seconds=self.settings.audio_chunk_seconds,
            transcription_fallback=getattr(self.transcriber, "fallback_model_name", None),
            extraction_fallback=getattr(self.extractor, "fallback_model_name", None),
            transient_retries=self.settings.gemini_transient_retries,
            request_timeout_seconds=self.settings.gemini_request_timeout_seconds,
        )
        should_skip_failed = existing and existing.get("status") == "failed" and (episode.synthetic or not retry_failed)
        if existing and (existing.get("status") in TERMINAL_STATES or should_skip_failed) and not force:
            if existing.get("status") in TERMINAL_STATES:
                self._clear_transcription_checkpoint(episode)
            journal.finish("skipped", pick_count=existing.get("pick_count", 0), note="Already processed; idempotent skip.")
            return PipelineResult(
                guid=episode.guid,
                status=existing["status"],
                output_directory=existing.get("output_directory"),
                pick_count=existing.get("pick_count", 0),
                message="Already processed; idempotent skip.",
            )

        review_path = review_file_path(self.settings.root / "data" / "reviews",
                                       episode.source_id or "mtg-fast-finance", episode.guid)
        if review_path.exists():
            raise ValueError("Episode has a saved review. Use the review workflow to preserve its corrections.")

        slug = episode_slug(episode.episode_number, episode.title, episode.guid)
        # Output directories are durable public identities. Metadata repairs can
        # change the preferred slug (for example, restoring an episode number),
        # but a forced rerun must replace the existing record in place rather
        # than create a second directory with the same GUID.
        relative_output = existing.get("output_directory") if existing else None
        output_parts = Path(relative_output).parts if isinstance(relative_output, str) else ()
        if len(output_parts) != 2 or output_parts[0] != "episodes" or output_parts[1] in {"", ".", ".."}:
            relative_output = f"episodes/{slug}"
        output_dir = self.settings.archive_dir / relative_output
        baseline_summary = None
        baseline_outputs: dict[str, str] = {}
        if force and (output_dir / "summary.json").exists():
            baseline_summary = load_json(output_dir / "summary.json", {})
            baseline_outputs = {name: (output_dir / name).read_text(encoding="utf-8") for name in ("summary.json", "summary.md", "metadata.json") if (output_dir / name).exists()}
            baseline_dir = self.settings.work_dir / "reprocess-baselines"
            baseline_dir.mkdir(parents=True, exist_ok=True)
            atomic_write_json(baseline_dir / f"{slug}.json", baseline_summary)
        if os.getenv("FFW_RECOVER_HOSTS", "").lower() == "true":
            return self._recover_published_hosts(episode, baseline_summary, baseline_outputs, output_dir,
                                                 relative_output, slug, journal)
        work_dir = self.settings.work_dir / slug
        work_dir.mkdir(parents=True, exist_ok=True)
        if not existing:
            self.state.discover(episode)
            existing = self.state.get(episode.guid)
        audit_targets = [self.state, self.transcriber, self.extractor]
        if hasattr(self.transcriber, "primary"):
            audit_targets.append(self.transcriber.primary)
        if self.pick_verifier is not None:
            audit_targets.append(self.pick_verifier)
        # Share availability observations across transcription, repairs and
        # extraction, but probe models anew on the next episode attempt.
        from .production import GeminiModelHealth
        model_health = GeminiModelHealth()
        for target in audit_targets:
            if hasattr(target, "model_health"):
                target.model_health = model_health
        prior_callbacks = [(target, getattr(target, "audit_callback", None)) for target in audit_targets]
        for target in audit_targets:
            target.audit_callback = journal.record
        self.extractor.audit_callback = lambda event, **details: journal.record(event, stage="extracting", **details)
        if existing.get("status") != "queued" or not existing.get("output_directory"):
            self.state.transition(episode.guid, "queued", output_directory=relative_output, pick_count=0, error=None)
        try:
            self.state.transition(episode.guid, "downloading")
            downloaded = self.downloader.download(episode, work_dir / "source-audio")
            self.state.transition(episode.guid, "downloaded")

            self.state.transition(episode.guid, "preparing")
            prepared_files = self.audio.prepare(downloaded, work_dir / "prepared-audio")
            self.state.transition(episode.guid, "transcribing")
            transcript_dir = self.settings.work_dir / "transcripts"
            transcript_path = transcript_dir / f"{slug}.json.gz"
            retained = None
            if transcript_path.exists() and (self.settings.reuse_transcripts or os.getenv("FFW_AUTO_REUSE_TRANSCRIPTS", "").lower() == "true"):
                with gzip.open(transcript_path, "rt", encoding="utf-8") as source:
                    retained = json.load(source)
                if not self.settings.reuse_transcripts and (
                    retained.get("episode", {}).get("guid") != episode.guid
                    or retained.get("episode", {}).get("audio_url") != episode.audio_url
                    or retained.get("transcription_prompt_version", retained.get("prompt_version")) != TRANSCRIPTION_PROMPT_VERSION
                ):
                    retained = None
            if os.getenv("FFW_REQUIRE_RETAINED", "").lower() == "true" and retained is None:
                raise ValueError("Reusable transcript unavailable; optional cleanup requires retained evidence.")
            if self.settings.reuse_transcripts or retained is not None:
                if not transcript_path.exists():
                    raise FileNotFoundError(f"Reusable transcript was not found for {episode.guid}.")
                if retained is None:
                    with gzip.open(transcript_path, "rt", encoding="utf-8") as source:
                        retained = json.load(source)
                retained_guid = retained.get("episode", {}).get("guid")
                if retained_guid != episode.guid or not isinstance(retained.get("transcript"), dict):
                    raise ValueError(f"Reusable transcript does not match episode {episode.guid}.")
                transcript = retained["transcript"]
                journal.record("transcript_reused", provider=transcript.get("provider"), model=transcript.get("model"))
                for sequence, segment in enumerate(transcript.get("segments", [])):
                    segment.setdefault("sequence", sequence)
            else:
                transcript = self.transcriber.transcribe(episode, prepared_files)
            from .transcript_timing import suspect_timing_chunks, unresolved_timing_chunks
            from .audio_dispositions import apply_non_speech_tail
            disposition = apply_non_speech_tail(
                self.settings.root, episode, downloaded, prepared_files, transcript,
                self.settings.audio_chunk_seconds,
            )
            if disposition:
                journal.record("inspected_non_speech_tail", chunk=disposition["chunk_index"] + 1,
                               source_sha256=disposition["source_sha256"], method=disposition["method"])
            if self.settings.retain_transcripts and not episode.synthetic:
                transcript_dir.mkdir(parents=True, exist_ok=True)
                with gzip.open(transcript_path, "wt", encoding="utf-8") as output:
                    json.dump({"episode": self._episode_metadata(episode), "pipeline_version": PIPELINE_VERSION,
                               "prompt_version": PROMPT_VERSION, "transcription_prompt_version": TRANSCRIPTION_PROMPT_VERSION, "transcript": transcript}, output, ensure_ascii=False)
            repaired_boundaries = {r["chunk"] * self.settings.audio_chunk_seconds for r in transcript.get("timing_repairs", [])}
            if repaired_boundaries:
                transcript["segments"] = [s for s in transcript.get("segments", [])
                                          if not (s.get("start") in repaired_boundaries and s.get("end") == s.get("start"))]
                for sequence, segment in enumerate(transcript["segments"]):
                    segment["sequence"] = sequence
            suspect_chunks = suspect_timing_chunks(transcript, self.settings.audio_chunk_seconds)
            if (os.getenv("FFW_REVIEW_REPAIR", "").lower() == "true"
                    or "timing_adjustment_chunks" in transcript) and transcript.get("timing_adjustments"):
                suspect_chunks = sorted(set(suspect_chunks) | set(unresolved_timing_chunks(transcript, len(prepared_files))))
            repair_limit = int(os.getenv("FFW_TIMING_REPAIR_MAX_CHUNKS", "2"))
            if repair_limit not in (2, 3, 4):
                raise ValueError("Timing repair budget must be 2, 3 or 4 chunks.")
            journal.record("timing_repair_plan", suspect_chunks=[i + 1 for i in suspect_chunks], repair_limit=repair_limit)
            incremental = os.getenv("FFW_INCREMENTAL_REPAIR", "").lower() == "true"
            if len(suspect_chunks) > repair_limit and not incremental:
                raise ValueError("Multiple chunks have suspect timing; manual review required before spending more calls.")
            for index in suspect_chunks[:repair_limit]:
                if index >= len(prepared_files):
                    raise ValueError("Transcript timing repair has no matching audio chunk.")
                chunk_episode = replace(episode, guid=episode.guid + f":timing-repair-{index}", duration_seconds=min(self.settings.audio_chunk_seconds, max(1, (episode.duration_seconds or len(prepared_files) * self.settings.audio_chunk_seconds) - index * self.settings.audio_chunk_seconds)))
                repair = getattr(self.transcriber, "repair", self.transcriber.transcribe)
                try:
                    repaired = repair(chunk_episode, [prepared_files[index]])
                except Exception as exc:
                    raise RuntimeError(f"Timing/coverage repair of original chunk {index + 1}/{len(prepared_files)} failed: {exc}") from exc
                if not repaired.get("segments") or suspect_timing_chunks(repaired, self.settings.audio_chunk_seconds):
                    raise ValueError("Replacement transcript has missing segments or an implausibly compressed clock.")
                offset = index * self.settings.audio_chunk_seconds
                stop = offset + self.settings.audio_chunk_seconds
                kept = [s for s in transcript.get("segments", []) if not (
                    offset <= float(s.get("start", 0)) < stop
                    or float(s.get("start", 0)) == stop and float(s.get("end", stop)) == stop
                )]
                for segment in repaired["segments"]:
                    segment["start"] += offset
                    segment["end"] += offset
                from .transcript_timing import retain_exact_speakers
                retained_speakers = retain_exact_speakers(transcript.get("segments", []), repaired["segments"])
                if retained_speakers:
                    journal.record("repair_speakers_retained", chunk=index + 1, segment_count=retained_speakers,
                                   method="unique_exact_utterance")
                transcript["segments"] = sorted(kept + repaired["segments"], key=lambda s: s["start"])
                for sequence, segment in enumerate(transcript["segments"]):
                    segment["sequence"] = sequence
                transcript.setdefault("timing_repairs", []).append({"chunk": index + 1, "method": "retranscribe_audio", "validated_audio": True, "timing_adjustments": repaired.get("timing_adjustments", 0), "usage": repaired.get("usage")})
                transcript["timing_adjustments"] = int(transcript.get("timing_adjustments", 0)) + int(repaired.get("timing_adjustments", 0))
                journal.record("transcript_timing_repaired", chunk=index + 1, method="retranscribe_audio", usage=repaired.get("usage"))
                # Persist each successful repair so a later chunk failure cannot
                # cause us to pay for the same successful repair on the next run.
                if self.settings.retain_transcripts and not episode.synthetic:
                    with gzip.open(transcript_path, "wt", encoding="utf-8") as output:
                        json.dump({"episode": self._episode_metadata(episode), "pipeline_version": PIPELINE_VERSION,
                                   "prompt_version": PROMPT_VERSION, "transcription_prompt_version": TRANSCRIPTION_PROMPT_VERSION, "transcript": transcript}, output, ensure_ascii=False)
            remaining_suspects = suspect_timing_chunks(transcript, self.settings.audio_chunk_seconds)
            if (os.getenv("FFW_REVIEW_REPAIR", "").lower() == "true"
                    or "timing_adjustment_chunks" in transcript) and transcript.get("timing_adjustments"):
                remaining_suspects = sorted(set(remaining_suspects) | set(unresolved_timing_chunks(transcript, len(prepared_files))))
            if remaining_suspects:
                journal.record("timing_repair_incomplete", suspect_chunks=[i + 1 for i in remaining_suspects])
                if incremental and len(suspect_chunks) > repair_limit:
                    raise RuntimeError("Timing repair progress saved; bounded continuation required for remaining chunks.")
                raise ValueError("Transcript timing repair left suspect coverage; manual review required.")
            if self.settings.retain_transcripts and not episode.synthetic:
                transcript_dir.mkdir(parents=True, exist_ok=True)
                with gzip.open(transcript_path, "wt", encoding="utf-8") as output:
                    json.dump({
                        "episode": self._episode_metadata(episode),
                        "pipeline_version": PIPELINE_VERSION,
                        "prompt_version": PROMPT_VERSION,
                        "transcription_prompt_version": TRANSCRIPTION_PROMPT_VERSION,
                        "transcript": transcript,
                    }, output, ensure_ascii=False, separators=(",", ":"))

            self.state.transition(episode.guid, "transcribed", transcription={
                "provider": transcript.get("provider", "mock"),
                "model": transcript.get("model", self.transcriber.model_name),
                "models": transcript.get("models", [transcript.get("model", self.transcriber.model_name)]),
                "chunk_count": transcript.get("chunk_count", len(prepared_files)),
                "duration_seconds": transcript.get("duration_seconds", episode.duration_seconds),
                "usage": transcript.get("usage"),
                "timing_adjustments": transcript.get("timing_adjustments", 0),
                "audio_dispositions": transcript.get("audio_dispositions", []),
            })

            self.state.transition(episode.guid, "extracting")
            extraction = self.extractor.extract(episode, transcript)
            if self.pick_verifier is not None:
                try:
                    extraction = self.pick_verifier.verify(episode, extraction, prepared_files)
                except Exception as verification_error:
                    journal.record("verification_warning", exception_class=type(verification_error).__name__, message=str(verification_error))
                    print(f"Targeted verification warning: {type(verification_error).__name__}: {verification_error}")
            warnings = [extraction.get("review_reason"), extraction.get("section", {}).get("review_reason")]
            if not extraction.get("recommendations"):
                warnings.append("Extraction returned zero picks; verify section coverage and recommendation intent against source evidence. This is not a confirmed no-recommendations episode.")
            if disposition:
                warnings.append("Final audio chunk has an inspected machine-supported non-speech disposition; source coverage remains needs review.")
            validated_repairs = {r["chunk"]: r for r in transcript.get("timing_repairs", []) if r.get("validated_audio")}
            fully_validated = len(validated_repairs) == len(prepared_files) and all(
                not r.get("timing_adjustments") for r in validated_repairs.values())
            if baseline_summary and fully_validated:
                from .transcript_timing import align_published_quotes
                aligned = align_published_quotes(baseline_summary.get("recommendations", []), transcript)
                if aligned:
                    # Align known records without discarding newly recovered picks.
                    for old in aligned:
                        matches = [pick for pick in extraction["recommendations"]
                                   if str(pick.get("card", "")).casefold() == str(old.get("card", "")).casefold()
                                   and all(pick.get(field) is None or pick.get(field) == old.get(field)
                                           for field in ("printing", "foil"))]
                        old_variants = [p for p in aligned if str(p.get("card", "")).casefold() == str(old.get("card", "")).casefold()]
                        if len(matches) == 1 and len(old_variants) == 1:
                            retained_fields = []
                            for field in ("printing", "foil", "hosts"):
                                missing = not matches[0].get(field) if field == "hosts" else matches[0].get(field) is None
                                if missing and old.get(field) is not None and (field != "hosts" or old[field]):
                                    matches[0][field] = old[field]
                                    retained_fields.append(field)
                            if retained_fields:
                                journal.record("published_identity_retained", card=old.get("card"), fields=retained_fields,
                                               method="unique_exact_audio_transcript_quote")
                            for field in ("start_seconds", "end_seconds", "identity_start_seconds", "identity_printing"):
                                if field in old:
                                    matches[0][field] = old[field]
                    journal.record("published_quotes_aligned", pick_count=len(aligned), method="unique_exact_audio_transcript_quote")
            if not episode.synthetic:
                assess_extraction_quality(episode, transcript, extraction)
                warnings.append(extraction.get("review_reason"))
            if unresolved_timing_chunks(transcript, len(prepared_files)):
                warnings.append("Some transcript timestamps needed corrections at audio boundaries; verify timing against the source audio.")
            from .transcript_timing import missing_recommendation_content
            missing_windows = missing_recommendation_content(transcript)
            if missing_windows:
                warnings.append("Full transcript contains recommendation content missing from timed segments; verify completeness against retained text/audio.")
                journal.record("transcript_content_gap", missing_recommendation_windows=missing_windows)
            if episode.source_id == "mtg-fast-finance" and 0 < len(extraction.get("recommendations", [])) < 4:
                warnings.append("Fewer than four MTG Fast Finance recommendations; verify section completeness.")
            extraction["review_reason"] = " ".join(dict.fromkeys(reason for reason in warnings if reason)) or None
            review_issues = classify_issue_severity(extraction, collect_review_issues(extraction, episode.duration_seconds))
            if review_issues:
                extraction["review_reason"] = " ".join(dict.fromkeys(issue["reason"] for issue in review_issues))
            journal.record("review_issues", issues=review_issues)
            extraction_usage = extraction.pop("_usage", None)
            extraction_model = extraction.pop("_extraction_model", self.extractor.model_name)
            self.state.transition(
                episode.guid, "extracted", extraction_usage=extraction_usage, extraction_model=extraction_model,
                review_reason=extraction.get("review_reason"), review_issues=review_issues,
            )
            final_status = episode.fixture.get("target_status", "complete") if episode.synthetic else (
                "needs_review" if any(issue.get("state") != "diagnostic" for issue in review_issues) or not extraction.get("recommendations")
                or any(pick.get("review_status") != "approved" for pick in extraction.get("recommendations", []))
                else "complete"
            )
            if final_status not in {"complete", "needs_review"}:
                final_status = "complete"
            if baseline_summary:
                for pick in extraction["recommendations"]:
                    matches = [old for old in baseline_summary.get("recommendations", [])
                               if str(old.get("card", "")).casefold() == str(pick.get("card", "")).casefold()
                               and old.get("printing") == pick.get("printing") and old.get("foil") == pick.get("foil")]
                    if len(matches) > 1:
                        matches = [old for old in matches if old.get("evidence_excerpt") == pick.get("evidence_excerpt")
                                   and old.get("start_seconds") == pick.get("start_seconds")]
                    if len(matches) == 1:
                        old = matches[0]
                        pick["identity_start_seconds"] = old.get("identity_start_seconds", old.get("start_seconds"))
                        if "identity_printing" in old:
                            pick["identity_printing"] = old["identity_printing"]
            summary = self._build_summary(episode, extraction, final_status)
            journal.record("extraction_summary", section={key: summary.get("section", {}).get(key) for key in
                           ("located", "label", "start_seconds", "end_seconds")},
                           pick_count=len(summary["recommendations"]), review_reason=extraction.get("review_reason"),
                           picks=[{key: pick.get(key) for key in ("card", "printing", "confidence", "review_status", "review_reason")}
                                  for pick in summary["recommendations"]])
            metadata = self._build_metadata(episode, final_status, relative_output, summary)
            self.state.transition(episode.guid, "validating")
            try:
                self._validate_before_publish(summary)
            except ValueError:
                atomic_write_json(self.settings.work_dir / "reprocess-reports" / f"{slug}.rejected.json", summary)
                journal.record("candidate_rejected", reason="prepublication_validation", pick_count=len(summary["recommendations"]))
                raise
            if baseline_summary is not None:
                atomic_write_json(self.settings.work_dir / "reprocess-reports" / f"{slug}.candidate.json", summary)
            if (
                baseline_summary is not None
                and baseline_summary.get("recommendations")
                and (
                    published_version_regression(baseline_summary, summary)
                    or not {p["id"] for p in baseline_summary["recommendations"]}.issubset(
                        {p["id"] for p in summary["recommendations"]})
                    or len(summary.get("recommendations", [])) < len(baseline_summary["recommendations"])
                    or not {str(p["card"]).casefold().strip() for p in baseline_summary["recommendations"]}.issubset(
                        {str(p["card"]).casefold().strip() for p in summary.get("recommendations", [])}
                    )
                )
            ):
                self.state.transition(episode.guid, "publishing")
                preserved = deepcopy(baseline_summary)
                preserved_pick_count = len(preserved["recommendations"])
                preserved_reason = " ".join(dict.fromkeys(filter(None, [
                    ZERO_PICK_REPROCESS_REVIEW, baseline_summary.get("processing", {}).get("review_reason"),
                    extraction.get("review_reason"),
                ])))
                self.state.transition(
                    episode.guid,
                    "needs_review",
                    output_directory=relative_output,
                    pick_count=preserved_pick_count,
                    review_reason=preserved_reason,
                    review_issues=collect_review_issues({**preserved, "review_reason": preserved_reason}, episode.duration_seconds),
                    error=None,
                )
                preserved["processing"] = self._processing_metadata(episode, "needs_review")
                self._validate_before_publish(preserved)
                output_dir.mkdir(parents=True, exist_ok=True)
                atomic_write_json(output_dir / "summary.json", preserved)
                atomic_write_text(output_dir / "summary.md", render_episode_markdown(preserved))
                metadata = self._build_metadata(episode, "needs_review", relative_output, preserved)
                atomic_write_json(output_dir / "metadata.json", metadata)
                report = compare_episode_summaries(baseline_summary, summary)
                report.update({
                    "published": False,
                    "preserved_previous": True,
                    "publication_block_reason": ZERO_PICK_REPROCESS_REVIEW,
                })
                report_dir = self.settings.work_dir / "reprocess-reports"
                report_dir.mkdir(parents=True, exist_ok=True)
                atomic_write_json(report_dir / f"{slug}.json", report)
                self._clear_transcription_checkpoint(episode)
                journal.finish("needs_review", pick_count=preserved_pick_count, preserved_previous=True, note=ZERO_PICK_REPROCESS_REVIEW)
                return PipelineResult(
                    guid=episode.guid,
                    status="needs_review",
                    output_directory=relative_output,
                    pick_count=preserved_pick_count,
                    message=ZERO_PICK_REPROCESS_REVIEW,
                )
            self.state.transition(episode.guid, "publishing")
            output_dir.mkdir(parents=True, exist_ok=True)
            atomic_write_json(output_dir / "metadata.json", metadata)
            atomic_write_json(output_dir / "summary.json", summary)
            atomic_write_text(output_dir / "summary.md", render_episode_markdown(summary))
            self.state.transition(
                episode.guid,
                final_status,
                output_directory=relative_output,
                pick_count=len(summary["recommendations"]),
                review_reason=extraction.get("review_reason"),
                error=None,
            )
            # Refresh durable outputs after the final transition so their audit history is complete.
            summary["processing"] = self._processing_metadata(episode, final_status)
            atomic_write_json(output_dir / "summary.json", summary)
            atomic_write_text(output_dir / "summary.md", render_episode_markdown(summary))
            metadata = self._build_metadata(episode, final_status, relative_output, summary)
            atomic_write_json(output_dir / "metadata.json", metadata)
            if baseline_summary is not None:
                report_dir = self.settings.work_dir / "reprocess-reports"
                report_dir.mkdir(parents=True, exist_ok=True)
                atomic_write_json(report_dir / f"{slug}.json", compare_episode_summaries(baseline_summary, summary))
            self._clear_transcription_checkpoint(episode)
            journal.finish(final_status, pick_count=len(summary["recommendations"]), local_outputs_written=True,
                           review_reason=extraction.get("review_reason"))
            return PipelineResult(
                guid=episode.guid,
                status=final_status,
                output_directory=relative_output,
                pick_count=len(summary["recommendations"]),
                message="Synthetic episode processed." if episode.synthetic else "Live episode processed.",
            )
        except Exception as exc:
            current = self.state.get(episode.guid) or {}
            failed_stage = current.get("status", "detected")
            journal.record("failure", stage=failed_stage, exception_class=type(exc).__name__, message=str(exc))
            category, retryable, provider_wide = classify_failure(str(exc))
            attempt_count = int(current.get("attempt_count", 0))
            exhausted = attempt_count >= self.settings.max_episode_attempts
            retryable = bool(not episode.synthetic and retryable and not exhausted)
            next_retry_at = None
            if retryable:
                next_retry_at = (
                    datetime.now(timezone.utc) + timedelta(hours=self.settings.retry_cooldown_hours)
                ).replace(microsecond=0).isoformat().replace("+00:00", "Z")
            failure_time = datetime.now(timezone.utc).isoformat()
            failure_error = renew_provider_outage({
                "stage": failed_stage, "message": safe_message(exc), "category": category,
                "synthetic": episode.synthetic, "retryable": retryable, "provider_wide": provider_wide,
                "attempt": attempt_count, "max_attempts": self.settings.max_episode_attempts,
                "next_retry_at": next_retry_at,
                "quarantined": bool(exhausted or (not retryable and not provider_wide)),
            }, failure_time)
            self.state.transition(
                episode.guid,
                "failed",
                output_directory=relative_output,
                pick_count=0,
                error=failure_error,
            )
            if baseline_summary is not None:
                failed_error = (self.state.get(episode.guid) or {}).get("error")
                published_status = baseline_summary.get("processing", {}).get("status", "needs_review")
                if published_status not in TERMINAL_STATES:
                    published_status = "needs_review"
                self.state.transition(
                    episode.guid, published_status, pick_count=len(baseline_summary.get("recommendations", [])),
                    error=existing.get("error"), last_attempt_error=failed_error,
                    review_reason=existing.get("review_reason"), review_issues=existing.get("review_issues", []),
                    transcription=existing.get("transcription"),
                    extraction_model=existing.get("extraction_model"), extraction_usage=existing.get("extraction_usage"),
                )
                # Roll back even a failure partway through writing the replacement.
                for name, contents in baseline_outputs.items():
                    atomic_write_text(output_dir / name, contents)
            else:
                output_dir.mkdir(parents=True, exist_ok=True)
                metadata = self._build_metadata(episode, "failed", relative_output, None)
                (output_dir / "summary.json").unlink(missing_ok=True)
                (output_dir / "summary.md").unlink(missing_ok=True)
                atomic_write_json(output_dir / "metadata.json", metadata)
            journal.finish("failed", pick_count=len(baseline_summary.get("recommendations", [])) if baseline_summary else 0,
                           preserved_previous=baseline_summary is not None)
            return PipelineResult(
                guid=episode.guid,
                status="failed",
                output_directory=relative_output,
                pick_count=0,
                message=str(exc),
            )
        finally:
            for target, callback in prior_callbacks:
                target.audit_callback = callback
            if not episode.synthetic:
                shutil.rmtree(work_dir, ignore_errors=True)

    def _recover_published_hosts(self, episode, baseline, baseline_outputs, output_dir, relative_output, slug, journal):
        """A metadata-only operation must never regenerate picks or timing."""
        work_dir = self.settings.work_dir / slug
        work_dir.mkdir(parents=True, exist_ok=True)
        try:
            if not baseline or baseline.get("processing", {}).get("status") not in TERMINAL_STATES:
                raise ValueError("Host recovery requires an exact forced published episode")
            from .reviews import load_episode_review
            if load_episode_review(self.settings.root / "data" / "reviews", baseline):
                raise ValueError("Host recovery cannot replace an existing human review")
            if not any(not p.get("hosts") for p in baseline["recommendations"]):
                journal.finish("skipped", pick_count=len(baseline["recommendations"]), note="All published picks already have host attribution.")
                return PipelineResult(episode.guid, baseline["processing"]["status"], relative_output,
                                      len(baseline["recommendations"]), "No missing attribution; zero model calls.")
            from .capacity import reserve
            reserve(self.settings.extraction_model, check_only=True, minimum_requests=2)
            transcript_path = self.settings.work_dir / "transcripts" / f"{slug}.json.gz"
            if not transcript_path.exists():
                raise ValueError("Host recovery requires the existing retained transcript")
            from .metadata_recovery import recover_hosts
            downloaded = self.downloader.download(episode, work_dir / "source-audio")
            report_path = self.settings.work_dir / "reprocess-reports" / f"{slug}-hosts.json"
            recovered, accepted = recover_hosts(episode, baseline, transcript_path, downloaded, work_dir,
                                                report_path, self.settings.extraction_model, journal.record)
            self._validate_before_publish(recovered)
            if accepted:
                metadata = load_json(output_dir / "metadata.json")
                metadata["processing"]["metadata_recovery"] = recovered["processing"]["metadata_recovery"]
                atomic_write_json(output_dir / "summary.json", recovered)
                atomic_write_text(output_dir / "summary.md", render_episode_markdown(recovered))
                atomic_write_json(output_dir / "metadata.json", metadata)
                self.state.transition(episode.guid, baseline["processing"]["status"],
                                      metadata_recovery=recovered["processing"]["metadata_recovery"])
            message = f"Recovered {len(accepted)} missing pick hosts; picks, timing and review status preserved."
            journal.finish(baseline["processing"]["status"], pick_count=len(baseline["recommendations"]),
                           metadata_only=True, accepted_host_count=len(accepted), note=message)
            return PipelineResult(episode.guid, baseline["processing"]["status"], relative_output,
                                  len(baseline["recommendations"]), message)
        except Exception as exc:
            for name, contents in baseline_outputs.items():
                atomic_write_text(output_dir / name, contents)
            journal.record("failure", stage="host_recovery", exception_class=type(exc).__name__, message=str(exc))
            journal.finish("failed", pick_count=len((baseline or {}).get("recommendations", [])),
                           metadata_only=True, preserved_previous=baseline is not None)
            return PipelineResult(episode.guid, "failed", relative_output, 0, str(exc))
        finally:
            if not episode.synthetic:
                shutil.rmtree(work_dir, ignore_errors=True)

    @staticmethod
    def _validate_before_publish(summary: dict[str, Any]) -> None:
        identities = set()
        recommendations = set()
        for pick in summary.get("recommendations", []):
            key = recommendation_key(pick)
            if pick.get("id") in identities or key in recommendations:
                raise ValueError("Duplicate recommendation identity in extraction; manual review required. Rejected candidate retained privately.")
            for target_name in ("entry_target", "exit_target"):
                defects = target_issues(pick.get(target_name), target_name)
                if defects:
                    raise ValueError(defects[0][1] + " Manual review required. Rejected candidate retained privately.")
            identities.add(pick.get("id"))
            recommendations.add(key)
            if not pick.get("card") or not pick.get("recommendation"):
                raise ValueError("Extraction contains a pick without card and recommendation text.")
            if pick.get("start_seconds") is None or not pick.get("evidence_excerpt"):
                raise ValueError("Every published pick requires a timestamp and compact evidence.")

    def _clear_transcription_checkpoint(self, episode: EpisodeCandidate) -> None:
        transcriber = self.transcriber
        clear = getattr(transcriber, "clear_checkpoint", None)
        if not callable(clear):
            clear = getattr(getattr(transcriber, "primary", None), "clear_checkpoint", None)
        if callable(clear):
            clear(episode)

    def _processing_metadata(self, episode: EpisodeCandidate, status: str) -> dict[str, Any]:
        state_record = self.state.get(episode.guid) or {}
        return {
            "status": status,
            "review_state": "needs_review" if status == "needs_review" else ("not_applicable" if status == "failed" else "approved"),
            "review_reason": state_record.get("review_reason") or episode.fixture.get("review_reason"),
            "review_issues": state_record.get("review_issues", []),
            "pipeline_version": PIPELINE_VERSION,
            "schema_version": SCHEMA_VERSION,
            "transcription_model": (state_record.get("transcription") or {}).get("model", self.transcriber.model_name),
            "extraction_model": state_record.get("extraction_model", self.extractor.model_name),
            "prompt_version": PROMPT_VERSION,
            "processed_at": state_record.get("updated_at") or utc_now(),
            "history": state_record.get("history", []),
            "error": state_record.get("error"),
            "transcription": state_record.get("transcription"),
            "extraction_usage": state_record.get("extraction_usage"),
        }

    def _episode_metadata(self, episode: EpisodeCandidate) -> dict[str, Any]:
        return {
            "guid": episode.guid,
            "episode_number": episode.episode_number,
            "title": episode.title,
            "published_at": episode.published_at,
            "audio_url": episode.audio_url,
            "episode_url": episode.episode_url,
            "duration_seconds": episode.duration_seconds if episode.duration_seconds is not None else episode.fixture.get("duration_seconds"),
            "hosts": episode.hosts,
            "description": episode.description,
            "source_id": episode.source_id,
            "source_name": episode.source_name,
            "source_url": episode.source_url,
            "extraction_profile": episode.extraction_profile,
        }

    def _build_summary(self, episode: EpisodeCandidate, extraction: dict[str, Any], status: str) -> dict[str, Any]:
        recommendations = []
        for source_pick in extraction["recommendations"]:
            pick = deepcopy(source_pick)
            pick.setdefault("foil", None)
            pick.setdefault("mentioned_price", None)
            pick.setdefault("review_reason", None)
            pick["id"] = stable_pick_id(
                episode.guid,
                pick["card"],
                pick.get("identity_start_seconds", pick.get("start_seconds")),
                pick.get("identity_printing", pick.get("printing")),
            )
            pick["timestamp"] = seconds_to_timestamp(pick.get("start_seconds"))
            pick["listen_url"] = f"{episode.audio_url}#t={pick['start_seconds']}" if pick.get("start_seconds") is not None else episode.audio_url
            recommendations.append(pick)
        return {
            "schema_version": SCHEMA_VERSION,
            "synthetic": episode.synthetic,
            "notice": "Synthetic fixture output. Not real podcast commentary or financial advice." if episode.synthetic else "Automated transcription and extraction; verify against the linked source audio.",
            "episode": self._episode_metadata(episode),
            "processing": self._processing_metadata(episode, status),
            "section": extraction["section"],
            "recommendations": recommendations,
        }

    def _build_metadata(
        self,
        episode: EpisodeCandidate,
        status: str,
        relative_output: str,
        summary: dict[str, Any] | None,
    ) -> dict[str, Any]:
        has_summary = summary is not None
        return {
            "schema_version": SCHEMA_VERSION,
            "synthetic": episode.synthetic,
            "notice": "Synthetic fixture metadata." if episode.synthetic else "Live automated pipeline metadata.",
            "episode": self._episode_metadata(episode),
            "processing": self._processing_metadata(episode, status),
            "outputs": {
                "metadata": f"{relative_output}/metadata.json",
                "summary_json": f"{relative_output}/summary.json" if has_summary else None,
                "summary_markdown": f"{relative_output}/summary.md" if has_summary else None,
            },
        }
