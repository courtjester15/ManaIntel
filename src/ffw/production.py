from __future__ import annotations

import hashlib
import gzip
import json
import math
import os
import re
import shutil
import subprocess
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import timezone
from copy import deepcopy
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse

from .config import Settings
from .detection import locate_recommendation_section
from .extraction_quality import assess_extraction_quality
from .identity import parse_episode_number
from .models import EpisodeCandidate

USER_AGENT = "ManaIntel/0.5 (+https://github.com/courtjester15/ManaIntel)"
ALLOWED_AUDIO_TYPES = {
    "audio/mpeg", "audio/mp3", "audio/mp4", "audio/x-m4a", "audio/wav",
    "audio/x-wav", "audio/webm", "application/octet-stream",
}


def _duration(value: str | None) -> int | None:
    if not value:
        return None
    parts = value.strip().split(":")
    try:
        numbers = [int(part) for part in parts]
    except ValueError:
        return None
    if len(numbers) == 3:
        return numbers[0] * 3600 + numbers[1] * 60 + numbers[2]
    if len(numbers) == 2:
        return numbers[0] * 60 + numbers[1]
    return numbers[0] if numbers else None


def parse_rss(
    xml_bytes: bytes, *, source_id: str = "mtg-fast-finance", source_name: str = "MTG Fast Finance",
    source_url: str = "https://www.mtgfastfinance.com/", extraction_profile: str = "cards_to_watch",
    namespace_guid: bool = False,
) -> list[EpisodeCandidate]:
    root = ET.fromstring(xml_bytes)
    episodes: list[EpisodeCandidate] = []
    for item in root.findall("./channel/item"):
        def value(name: str) -> str:
            node = item.find(name)
            return (node.text or "").strip() if node is not None else ""

        title = value("title") or "Untitled episode"
        description = value("description")
        enclosure = item.find("enclosure")
        audio_url = (enclosure.get("url") or "").strip() if enclosure is not None else ""
        parsed_audio = urlparse(audio_url)
        if parsed_audio.scheme != "https" or not parsed_audio.netloc:
            continue
        guid = value("guid")
        if not guid:
            guid = "enclosure-sha256:" + hashlib.sha256(audio_url.encode("utf-8")).hexdigest()
        published_raw = value("pubDate")
        try:
            published = parsedate_to_datetime(published_raw)
            if published.tzinfo is None:
                published = published.replace(tzinfo=timezone.utc)
            published_at = published.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        except (TypeError, ValueError, OverflowError):
            continue
        creator = value("{http://purl.org/dc/elements/1.1/}creator") or value("{http://www.itunes.com/dtds/podcast-1.0.dtd}author")
        hosts = [part.strip() for part in re.split(r"\s*(?:,|&| and )\s*", creator) if part.strip()]
        duration = _duration(value("{http://www.itunes.com/dtds/podcast-1.0.dtd}duration"))
        canonical_guid = f"{source_id}:{guid}" if namespace_guid else guid
        episodes.append(EpisodeCandidate(
            guid=canonical_guid,
            episode_number=parse_episode_number(title, description),
            title=title,
            published_at=published_at,
            audio_url=audio_url,
            episode_url=value("link") or audio_url,
            hosts=hosts,
            description=description or None,
            duration_seconds=duration,
            feed_metadata={
                "original_guid": value("guid") or None,
                "published_raw": published_raw,
                "enclosure_type": enclosure.get("type") if enclosure is not None else None,
                "enclosure_length": enclosure.get("length") if enclosure is not None else None,
            },
            source_id=source_id,
            source_name=source_name,
            source_url=source_url,
            extraction_profile=extraction_profile,
        ))
    unique = {episode.guid: episode for episode in episodes}
    return sorted(unique.values(), key=lambda episode: (episode.published_at, episode.guid))


class LiveFeedSource:
    def __init__(
        self, feed_url: str, timeout: int = 30, max_bytes: int = 2_000_000,
        opener: Callable[..., Any] = urllib.request.urlopen, *, source_id: str = "mtg-fast-finance",
        source_name: str = "MTG Fast Finance", source_url: str = "https://www.mtgfastfinance.com/",
        extraction_profile: str = "cards_to_watch", namespace_guid: bool = False,
    ) -> None:
        self.feed_url = feed_url
        self.timeout = timeout
        self.max_bytes = max_bytes
        self.opener = opener
        self.source_id = source_id
        self.source_name = source_name
        self.source_url = source_url
        self.extraction_profile = extraction_profile
        self.namespace_guid = namespace_guid

    def episodes(self) -> list[EpisodeCandidate]:
        if urlparse(self.feed_url).scheme != "https":
            raise ValueError("FFW feed URL must use HTTPS.")
        request = urllib.request.Request(self.feed_url, headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/xml"})
        with self.opener(request, timeout=self.timeout) as response:
            payload = response.read(self.max_bytes + 1)
            if len(payload) > self.max_bytes:
                raise ValueError("Podcast RSS exceeds the configured safety limit.")
            return parse_rss(
                payload, source_id=self.source_id, source_name=self.source_name,
                source_url=self.source_url, extraction_profile=self.extraction_profile,
                namespace_guid=self.namespace_guid,
            )


class CombinedFeedSource:
    def __init__(self, sources: list[LiveFeedSource]) -> None:
        self.sources = sources

    def episodes(self) -> list[EpisodeCandidate]:
        episodes: list[EpisodeCandidate] = []
        errors: list[str] = []
        for source in self.sources:
            try:
                episodes.extend(source.episodes())
            except Exception as exc:
                errors.append(f"{source.source_name}: {type(exc).__name__}: {exc}")
        if not episodes and errors:
            raise RuntimeError("All configured podcast feeds failed: " + "; ".join(errors))
        if errors:
            print("Feed warning: " + "; ".join(errors))
        return sorted(episodes, key=lambda episode: (episode.published_at, episode.guid))

    def episodes_for(self, source_id: str) -> list[EpisodeCandidate]:
        for source in self.sources:
            if source.source_id == source_id:
                return source.episodes()
        raise ValueError(f"Source {source_id!r} is not configured.")


class StreamingDownloader:
    def __init__(self, max_bytes: int, timeout: int, opener: Callable[..., Any] = urllib.request.urlopen) -> None:
        self.max_bytes = max_bytes
        self.timeout = timeout
        self.opener = opener

    def download(self, episode: EpisodeCandidate, destination: Path) -> Path:
        if urlparse(episode.audio_url).scheme != "https":
            raise ValueError("Audio enclosure must use HTTPS.")
        destination = destination.with_suffix(".mp3")
        part = destination.with_suffix(destination.suffix + ".part")
        destination.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(episode.audio_url, headers={"User-Agent": USER_AGENT, "Accept": "audio/*"})
        try:
            with self.opener(request, timeout=self.timeout) as response, part.open("wb") as output:
                final_url = response.geturl()
                if urlparse(final_url).scheme != "https":
                    raise ValueError("Audio redirect did not remain on HTTPS.")
                content_type = response.headers.get_content_type().lower()
                if content_type not in ALLOWED_AUDIO_TYPES and not content_type.startswith("audio/"):
                    raise ValueError(f"Unexpected audio content type: {content_type}")
                declared = response.headers.get("Content-Length")
                if declared and int(declared) > self.max_bytes:
                    raise ValueError("Audio exceeds configured maximum size.")
                total = 0
                while chunk := response.read(1024 * 1024):
                    total += len(chunk)
                    if total > self.max_bytes:
                        raise ValueError("Audio exceeds configured maximum size.")
                    output.write(chunk)
                if total == 0:
                    raise ValueError("Downloaded audio was empty.")
            part.replace(destination)
            return destination
        except Exception:
            part.unlink(missing_ok=True)
            raise


class FfmpegAudioProcessor:
    def __init__(self, chunk_seconds: int = 900) -> None:
        self.chunk_seconds = chunk_seconds

    def prepare(self, source: Path, destination: Path) -> list[Path]:
        if shutil.which("ffmpeg") is None:
            raise RuntimeError("ffmpeg is required for live audio preparation.")
        output_dir = destination.parent / "chunks"
        output_dir.mkdir(parents=True, exist_ok=True)
        pattern = output_dir / "chunk-%03d.mp3"
        command = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
            "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k", "-f", "segment",
            "-segment_time", str(self.chunk_seconds), "-reset_timestamps", "1", str(pattern),
        ]
        completed = subprocess.run(command, capture_output=True, text=True, timeout=1800)
        if completed.returncode:
            raise RuntimeError(f"ffmpeg failed: {completed.stderr[-500:]}")
        chunks = sorted(output_dir.glob("chunk-*.mp3"))
        if not chunks:
            raise RuntimeError("ffmpeg produced no audio chunks.")
        return chunks


class OpenAITranscriber:
    def __init__(self, model_name: str, chunk_seconds: int) -> None:
        self.model_name = model_name
        self.chunk_seconds = chunk_seconds

    def transcribe(self, episode: EpisodeCandidate, audio_files: list[Path]) -> dict[str, Any]:
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY is required for live transcription.")
        from openai import OpenAI
        client = OpenAI()
        segments: list[dict[str, Any]] = []
        texts: list[str] = []
        usage: list[dict[str, Any]] = []
        for index, path in enumerate(audio_files):
            with path.open("rb") as audio:
                response = client.audio.transcriptions.create(
                    model=self.model_name,
                    file=audio,
                    response_format="diarized_json",
                    chunking_strategy="auto",
                )
            payload = response.model_dump() if hasattr(response, "model_dump") else dict(response)
            if payload.get("usage"):
                usage.append(payload["usage"])
            offset = index * self.chunk_seconds
            texts.append(str(payload.get("text", "")))
            for segment in payload.get("segments", []):
                segment = dict(segment)
                segment["start"] = float(segment.get("start", 0)) + offset
                segment["end"] = float(segment.get("end", segment["start"] - offset)) + offset
                segment["sequence"] = len(segments)
                segments.append(segment)
            if timing_adjustments > prior_adjustments:
                timing_adjustment_chunks.append(index)
        segments.sort(key=lambda item: item["start"])
        return {
            "synthetic": False,
            "provider": "OpenAI",
            "model": self.model_name,
            "text": "\n".join(texts),
            "segments": segments,
            "chunk_count": len(audio_files),
            "duration_seconds": episode.duration_seconds,
            "usage": usage or None,
        }


TRANSCRIPT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["text", "segments"],
    "properties": {
        "text": {"type": "string"},
        "segments": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["start", "end", "text", "speaker"],
                "properties": {
                    "start": {"type": "number"},
                    "end": {"type": "number"},
                    "text": {"type": "string"},
                    "speaker": {"type": ["string", "null"]},
                },
            },
        },
    },
}


def _json_from_model_text(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


class GeminiMalformedJSONError(ValueError):
    """Gemini returned text that could not be decoded as its requested JSON shape."""


def _gemini_finish_reason(response: Any) -> str:
    candidates = getattr(response, "candidates", None) or []
    reason = getattr(candidates[0], "finish_reason", None) if candidates else None
    value = getattr(reason, "value", reason)
    return str(value or "not reported")


def _inline_json_schema_refs(schema: dict[str, Any]) -> dict[str, Any]:
    """Inline local $defs references for Gemini's narrower structured-output support."""
    copied = deepcopy(schema)
    defs = copied.pop("$defs", {})

    def visit(value: Any) -> Any:
        if isinstance(value, dict):
            ref = value.get("$ref")
            if isinstance(ref, str) and ref.startswith("#/$defs/"):
                name = ref.removeprefix("#/$defs/")
                return visit(deepcopy(defs[name]))
            return {key: visit(item) for key, item in value.items()}
        if isinstance(value, list):
            return [visit(item) for item in value]
        return value

    return visit(copied)


def _is_gemini_schema_error(exc: Exception) -> bool:
    if isinstance(exc, GeminiMalformedJSONError):
        return False
    text = str(exc).lower()
    return any(token in text for token in ("schema", "response_json_schema", "response_schema", "json", "invalid_argument"))


def _is_transient_gemini_error(exc: Exception) -> bool:
    try:
        import httpx
        transport_errors = (httpx.TransportError,)
    except ImportError:
        transport_errors = ()  # Network-free installations need no provider SDK.
    if isinstance(exc, (*transport_errors, ConnectionError, TimeoutError)):
        return True
    if isinstance(exc, (GeminiMalformedJSONError, json.JSONDecodeError)):
        return True
    text = str(exc).lower()
    return any(token in text for token in (
        "408", "429", "500", "502", "503", "504", "connection reset",
        "deadline_exceeded", "rate limit", "resource_exhausted", "server disconnected",
        "temporarily unavailable", "timed out", "timeout", "incomplete chunked read", "peer closed connection",
    ))


def _is_gemini_quota_error(exc: Exception) -> bool:
    text = str(exc).lower()
    return "429" in text or "resource_exhausted" in text or "quota exceeded" in text


def _gemini_model_available(model: str, original_error: Exception | None = None) -> bool:
    """Only a model-local cooldown permits moving to another model."""
    from .capacity import CapacityStopped, is_daily_quota_error, reserve
    if original_error is not None and is_daily_quota_error(original_error):
        raise original_error
    try:
        reserve(model, check_only=True)
    except CapacityStopped as stopped:
        if stopped.scope == "model":
            return False
        if stopped.scope == "quota" and original_error is not None:
            raise original_error
        raise
    return True


def _gemini_generate_json(client: Any, types: Any, *, model: str, contents: list[Any], schema: dict[str, Any], observer: Callable[..., None] | None = None, allow_schema_fallback: bool = True) -> dict[str, Any]:
    attempts = [
        {"response_mime_type": "application/json", "response_json_schema": schema},
        {"response_mime_type": "application/json", "response_schema": schema},
        {"response_mime_type": "application/json"},
    ]
    last_error: Exception | None = None
    if not allow_schema_fallback:
        attempts = attempts[:1]
    for config_kwargs in attempts:
        started = time.monotonic()
        diagnostics: dict[str, Any] = {}
        request_contents = contents
        if "response_json_schema" not in config_kwargs and "response_schema" not in config_kwargs:
            request_contents = [*contents, "Required JSON schema:\n" + json.dumps(schema, ensure_ascii=False)]
        from .capacity import reserve, record_failure
        ticket = reserve(model)
        try:
            response = client.models.generate_content(
                model=model,
                contents=request_contents,
                config=types.GenerateContentConfig(**config_kwargs),
            )
            usage = getattr(response, "usage_metadata", None)
            usage = usage.model_dump() if hasattr(usage, "model_dump") else (dict(usage) if usage else None)
            diagnostics = {"finish_reason": _gemini_finish_reason(response), "provider_usage": usage,
                           "response_characters": len(getattr(response, "text", "") or "")}
            try:
                if diagnostics["finish_reason"] == "MAX_TOKENS":
                    raise GeminiMalformedJSONError("Gemini output truncated; finish reason: MAX_TOKENS.")
                payload = _json_from_model_text(getattr(response, "text", "") or "{}")
            except json.JSONDecodeError as exc:
                finish_reason = _gemini_finish_reason(response)
                raise GeminiMalformedJSONError(
                    f"Gemini returned malformed JSON ({exc.msg} at line {exc.lineno}, column {exc.colno}; "
                    f"finish reason: {finish_reason})."
                ) from exc
            payload["_usage"] = usage
            if observer:
                observer("model_call", model=model, outcome="success", request_seconds=round(time.monotonic() - started, 3), **diagnostics)
            return payload
        except Exception as exc:
            record_failure(ticket, exc)
            if observer:
                status = getattr(exc, "code", None) or getattr(exc, "status_code", None)
                status = int(status) if isinstance(status, (int, str)) and str(status).isdigit() else None
                observer("model_call", model=model, outcome="failed", exception_class=type(exc).__name__,
                         message=str(exc), http_status=status, request_seconds=round(time.monotonic() - started, 3), **diagnostics)
            if not _is_gemini_schema_error(exc) or config_kwargs == attempts[-1]:
                raise
            last_error = exc
    raise RuntimeError(f"Gemini JSON generation failed: {last_error}")


def _clock_transcript_schema() -> dict[str, Any]:
    schema = deepcopy(TRANSCRIPT_SCHEMA)
    for field in ("start", "end"):
        schema["properties"]["segments"]["items"]["properties"][field] = {
            "type": "string", "pattern": r"^\d{1,2}:[0-5]\d(?:\.\d+)?$",
            "description": "Time relative to this clip as MM:SS.mmm, beginning at 00:00.000.",
        }
    return schema


class GeminiModelHealth:
    """Suppress a primary after repeated availability failures in one attempt."""

    def __init__(self) -> None:
        self.failures: dict[str, int] = {}

    def failed(self, model: str, exc: Exception, observer: Any = None) -> None:
        if isinstance(exc, (GeminiMalformedJSONError, json.JSONDecodeError)) or not _is_transient_gemini_error(exc):
            return
        count = self.failures.get(model, 0)
        self.failures[model] = 2 if _is_gemini_quota_error(exc) else count + 1
        if count < 2 <= self.failures[model] and observer:
            observer("model_circuit_opened", model=model, reason="repeated availability failures")

    def succeeded(self, model: str) -> None:
        self.failures.pop(model, None)

    def skip(self, model: str, primary: str, fallback: str | None, observer: Any = None) -> bool:
        if fallback and model == primary and self.failures.get(model, 0) >= 2:
            if observer:
                observer("model_circuit_skipped", model=model)
            return True
        return False


class GeminiTranscriber:
    def __init__(
        self,
        model_name: str,
        chunk_seconds: int,
        fallback_model_name: str | None = None,
        transient_retries: int = 2,
        retry_delay_seconds: float = 30.0,
        request_timeout_seconds: float = 180.0,
        checkpoint_root: Path | None = None,
        *,
        repair_fallback_model_name: str | None = None,
    ) -> None:
        self.model_name = model_name
        self.chunk_seconds = chunk_seconds
        self.fallback_model_name = fallback_model_name if fallback_model_name != model_name else None
        self.repair_fallback_model_name = (
            repair_fallback_model_name if repair_fallback_model_name != model_name else None
        ) or self.fallback_model_name
        self.transient_retries = max(0, transient_retries)
        self.retry_delay_seconds = max(0.0, retry_delay_seconds)
        self.request_timeout_seconds = max(1.0, request_timeout_seconds)
        self.checkpoint_root = checkpoint_root
        self.model_health = GeminiModelHealth()
        self.rescue_call_limit = 8
        self._rescue_calls_remaining = self.rescue_call_limit

    @staticmethod
    def _episode_checkpoint_name(episode: EpisodeCandidate) -> str:
        return hashlib.sha256(episode.guid.encode("utf-8")).hexdigest()[:24]

    def _checkpoint_dir(self, episode: EpisodeCandidate) -> Path | None:
        return self.checkpoint_root / self._episode_checkpoint_name(episode) if self.checkpoint_root else None

    def clear_checkpoint(self, episode: EpisodeCandidate) -> None:
        checkpoint_dir = self._checkpoint_dir(episode)
        if checkpoint_dir is not None:
            shutil.rmtree(checkpoint_dir, ignore_errors=True)

    def _checkpoint_fingerprint(
        self, episode: EpisodeCandidate, audio_files: list[Path], prompt: str,
    ) -> str:
        # Adaptive repair routing can change without discarding already validated clips.
        audio = []
        for path in audio_files:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            audio.append({"name": path.name, "size": path.stat().st_size, "sha256": digest})
        value = {
            "version": 1,
            "guid": episode.guid,
            "audio_url": episode.audio_url,
            "model": self.model_name,
            "fallback_model": self.fallback_model_name,
            "chunk_seconds": self.chunk_seconds,
            "prompt": prompt,
            "audio": audio,
        }
        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    def _load_chunk_checkpoint(
        self, episode: EpisodeCandidate, index: int, chunk_count: int, fingerprint: str, suffix: str = "",
    ) -> tuple[dict[str, Any], str, float] | None:
        checkpoint_dir = self._checkpoint_dir(episode)
        if checkpoint_dir is None:
            return None
        path = checkpoint_dir / f"chunk-{index:03d}{suffix}.json"
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
            if saved.get("fingerprint") != fingerprint and getattr(self, "audit_callback", None):
                self.audit_callback("checkpoint_invalidated", chunk=index + 1, reason="audio/prompt/model configuration changed")
            if (
                saved.get("fingerprint") != fingerprint
                or saved.get("chunk_index") != index
                or saved.get("chunk_count") != chunk_count
                or not isinstance(saved.get("payload"), dict)
                or not isinstance(saved.get("model"), str)
            ):
                return None
            return saved["payload"], saved["model"], float(saved.get("request_seconds", 0.0))
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return None

    def _save_chunk_checkpoint(
        self,
        episode: EpisodeCandidate,
        index: int,
        chunk_count: int,
        fingerprint: str,
        payload: dict[str, Any],
        model: str,
        request_seconds: float,
        suffix: str = "",
    ) -> None:
        checkpoint_dir = self._checkpoint_dir(episode)
        if checkpoint_dir is None:
            return
        checkpoint_dir.mkdir(parents=True, exist_ok=True)
        path = checkpoint_dir / f"chunk-{index:03d}{suffix}.json"
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps({
            "version": 1,
            "fingerprint": fingerprint,
            "chunk_index": index,
            "chunk_count": chunk_count,
            "model": model,
            "request_seconds": request_seconds,
            "payload": payload,
        }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        os.replace(temporary, path)
        if payload.get("segments") and getattr(self, "audit_callback", None):
            self.audit_callback("transcription_checkpoint_saved", chunk=index + 1, model=model)

    def _transcribe_chunk(
        self,
        client: Any,
        types: Any,
        contents: list[Any],
        *,
        episode: EpisodeCandidate | None = None,
        index: int = 0,
        fingerprint: str = "",
    ) -> tuple[dict[str, Any], str]:
        bounded_schema = _clock_transcript_schema()
        models = [self.model_name]
        if self.fallback_model_name:
            models.append(self.fallback_model_name)
        transient_errors: list[str] = []
        last_error: Exception | None = None
        for model_index, model in enumerate(models):
            observer = getattr(self, "audit_callback", None)
            if not _gemini_model_available(model):
                continue
            if self.model_health.skip(model, self.model_name, self.fallback_model_name, observer):
                continue
            attempts = 1 + self.transient_retries if model_index == 0 else 1
            for attempt in range(attempts):
                try:
                    payload = _gemini_generate_json(
                        client,
                        types,
                        model=model,
                        contents=contents,
                        schema=bounded_schema,
                        observer=getattr(self, "audit_callback", None),
                    )
                    from .transcript_timing import clock_string_segments
                    try:
                        payload = clock_string_segments(payload)
                    except ValueError as exc:
                        if episode is not None:
                            try:
                                self._save_rejected_transcript(
                                    episode, index, "clock", model, payload,
                                    {"chunk": index + 1, "fingerprint": fingerprint},
                                    kind="rejected_transcription_clock",
                                )
                            except OSError:
                                if observer:
                                    observer("transcription_clock_evidence_write_failed", model=model)
                        raise GeminiMalformedJSONError("Malformed JSON transcript clock format; expected explicit MM:SS.mmm strings.") from exc
                    self.model_health.succeeded(model)
                    return payload, model
                except Exception as exc:
                    if not _is_transient_gemini_error(exc):
                        raise
                    self.model_health.failed(model, exc, observer)
                    last_error = exc
                    transient_errors.append(f"{model} attempt {attempt + 1}: {type(exc).__name__}: {exc}")
                    # Preserve the provider error without retrying a cooled-down
                    # model. A distinct fallback still passes its own capacity
                    # check on the next iteration; shared stops propagate.
                    if not _gemini_model_available(model, exc):
                        if model_index + 1 < len(models):
                            break
                        raise
                    # Truncated output will not improve by repeating the same chunk/model.
                    if "MAX_TOKENS" in str(exc):
                        break
                    # A daily/model quota response will not recover by repeating
                    # the same model. Move directly to the same-key fallback.
                    if _is_gemini_quota_error(exc):
                        break
                    if self.fallback_model_name and self.model_health.failures.get(model, 0) >= 2:
                        break
                    if attempt + 1 < attempts and self.retry_delay_seconds:
                        time.sleep(self.retry_delay_seconds * (2 ** attempt))
        if last_error is None:
            from .capacity import CapacityStopped
            raise CapacityStopped("Shared capacity stop: all configured models are unavailable.", scope="model")
        details = "; ".join(transient_errors)
        raise RuntimeError(f"Gemini transcription models exhausted after transient errors: {details}") from last_error

    def _save_rejected_transcript(self, episode: EpisodeCandidate, index: int, part: int | str,
                                  model: str, payload: dict, metrics: dict, *, kind: str) -> None:
        if self.checkpoint_root:
            evidence = self.checkpoint_root.parent / "transcripts"
            evidence.mkdir(parents=True, exist_ok=True)
            encoded = json.dumps({"model": model, "payload": payload, "metrics": metrics},
                                 ensure_ascii=False, sort_keys=True)
            digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:16]
            name = f"rejected-{self._episode_checkpoint_name(episode)}-{index}-{part}-{digest}.json.gz"
            temporary = evidence / (name + ".tmp")
            with gzip.open(temporary, "wt", encoding="utf-8") as output:
                json.dump({"kind": kind, "episode_guid": episode.guid,
                           "model": model, "metrics": metrics, "transcript": payload}, output, ensure_ascii=False)
            temporary.replace(evidence / name)

    def _reject_timing_payload(self, episode: EpisodeCandidate, index: int, part: int,
                               model: str, payload: dict, metrics: dict, observe: Any) -> None:
        observe("repair_timing_rejected", model=model, **metrics)
        self._save_rejected_transcript(episode, index, part, model, payload, metrics,
                                       kind="rejected_timing_repair")
        raise GeminiMalformedJSONError("Malformed JSON transcript content: split repair has missing segments or compressed timestamps.")

    def _rescue_chunk(self, client: Any, types: Any, episode: EpisodeCandidate, path: Path,
                      index: int, chunk_count: int, fingerprint: str, prompt: str) -> tuple[dict[str, Any], str]:
        """Halves for truncation, quarters for timing repair; retain successes."""
        observer = getattr(self, "audit_callback", None)
        checkpoint_dir = self._checkpoint_dir(episode)
        plan_path = checkpoint_dir / f"chunk-{index:03d}-split.json" if checkpoint_dir else None
        measured = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=30,
        )
        if measured.returncode:
            raise RuntimeError("ffprobe failed while measuring MAX_TOKENS rescue chunk.")
        duration = float(measured.stdout.strip())
        if not math.isfinite(duration) or duration <= 2:
            raise ValueError("MAX_TOKENS rescue requires a finite audio duration greater than two seconds.")
        parts = 4 if getattr(self, "force_split", False) else 2
        half = duration / parts
        if plan_path:
            checkpoint_dir.mkdir(parents=True, exist_ok=True)
            from .utils import atomic_write_json
            atomic_write_json(plan_path, {"fingerprint": fingerprint, "duration": duration})
        payloads = []
        used_models = []
        rescue_dir = path.parent / f"{path.stem}-rescue"
        rescue_dir.mkdir(parents=True, exist_ok=True)
        try:
            for part in range(parts):
                suffix = f"-quarter-{part}" if parts == 4 else f"-half-{part}"
                saved = self._load_chunk_checkpoint(episode, index, chunk_count, fingerprint + f":split-v1:{duration}", suffix)
                if saved and getattr(self, "force_split", False) and (
                    saved[0].get("_timing_adjustments", 0) or saved[0].get("_clip_end_trim", 0) > 1.0
                ):
                    saved = None
                if saved:
                    payload, model, seconds = saved
                    if observer:
                        observer("checkpoint_reused", chunk=index + 1, subchunk=part + 1, model=model)
                else:
                    audio = rescue_dir / f"half-{part}.mp3"
                    prepared = subprocess.run(
                        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(path),
                         "-ss", str(part * half), "-t", str(half), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k", str(audio)],
                        capture_output=True, text=True, timeout=180,
                    )
                    if prepared.returncode or not audio.exists() or not audio.stat().st_size:
                        raise RuntimeError("ffmpeg failed preparing MAX_TOKENS rescue half.")
                    started = time.monotonic()
                    def observe(event: str, **details: Any) -> None:
                        if observer:
                            observer(event, chunk=index + 1, subchunk=part + 1, stage="transcribing", **details)
                    schema = _clock_transcript_schema()
                    clock_instruction = (
                        " Use explicit MM:SS.mmm clock strings, never numeric timestamps. "
                        "One minute thirty seconds is 01:30.000. Start the clock at 00:00.000 for this clip."
                    )
                    if getattr(self, "force_split", False):
                        payload, model = self._repair_clip(client, types, episode, audio, half, fingerprint + f":quarter:{part}", 0, observe)
                    else:
                        errors = []
                        for model in dict.fromkeys(filter(None, [self.model_name, self.fallback_model_name])):
                            if self.model_health.skip(model, self.model_name, self.fallback_model_name, observe):
                                continue
                            if self._rescue_calls_remaining <= 0:
                                raise RuntimeError("Transcription split recovery call budget exhausted; retry resumes saved chunks and halves.")
                            self._rescue_calls_remaining -= 1
                            try:
                                payload = _gemini_generate_json(
                                    client, types, model=model,
                                    contents=[("Transcribe this Magic podcast audio clip, preserving spoken card names, prices and speakers."
                                               if parts == 4 else prompt) + f" This clip lasts {half} seconds." + clock_instruction,
                                              types.Part.from_bytes(data=audio.read_bytes(), mime_type="audio/mpeg")],
                                    schema=schema, observer=observe, allow_schema_fallback=False,
                                )
                                from .transcript_timing import clock_string_segments, suspect_timing_chunks
                                try:
                                    checked = clock_string_segments(payload)
                                except ValueError:
                                    self._reject_timing_payload(episode, index, part, model, payload,
                                                               {"clip_seconds": half, "reason": "invalid_clock_format"}, observe)
                                payload = checked
                                self.model_health.succeeded(model)
                                break
                            except Exception as exc:
                                if not _is_transient_gemini_error(exc):
                                    raise
                                self.model_health.failed(model, exc, observe)
                                errors.append(f"{model}: {type(exc).__name__}: {exc}")
                        else:
                            raise RuntimeError(f"Split repair clip {part + 1}/{parts} exhausted: {'; '.join(errors)}")
                    seconds = round(time.monotonic() - started, 3)
                    self._save_chunk_checkpoint(episode, index, chunk_count, fingerprint + f":split-v1:{duration}", payload, model, seconds, suffix)
                adjusted = deepcopy(payload)
                used_models.append(model)
                from .transcript_timing import normalize_integer_clock
                adjusted = normalize_integer_clock(adjusted, half)
                for segment in adjusted.get("segments", []):
                    start = min(max(float(segment.get("start", 0)), 0), half)
                    end = min(max(float(segment.get("end", start)), start), half)
                    segment.update(start=start + part * half, end=end + part * half)
                payloads.append(adjusted)
            return {"text": "\n".join(str(item.get("text", "")) for item in payloads),
                    "segments": [segment for item in payloads for segment in item.get("segments", [])],
                    "timing_adjustments": sum(item.get("_timing_adjustments", int(item.get("_clip_end_trim", 0) > 1.0)) for item in payloads),
                    "boundary_trim_seconds": sum(item.get("_clip_end_trim", 0) for item in payloads),
                    "_usage": {"rescue_subchunks": [item.get("_usage") for item in payloads]}}, " + ".join(dict.fromkeys(used_models))
        finally:
            shutil.rmtree(rescue_dir, ignore_errors=True)

    def _repair_clip(self, client, types, episode, audio, duration, fingerprint, depth, observe):
        """Refine only rejected clips, retaining child progress and a hard call cap."""
        from .transcript_timing import clock_string_segments, suspect_timing_chunks, missing_recommendation_content
        saved = self._load_chunk_checkpoint(episode, 0, 1, fingerprint, "-adaptive-" + hashlib.sha256(fingerprint.encode()).hexdigest()[:16])
        needs_refinement = bool(saved and (saved[0].get("_timing_adjustments", 0)
                                          or saved[0].get("_clip_end_trim", 0) > 1.0))
        if saved and saved[0].get("segments") and not needs_refinement:
            observe("checkpoint_reused", model=saved[1], repair_depth=depth)
            return saved[0], saved[1]
        split_planned = bool(saved and (saved[0].get("split_planned") or needs_refinement))
        if split_planned and depth >= 2:
            raise GeminiMalformedJSONError("Repair clip still has material endpoint drift at maximum subdivision depth.")
        if not split_planned:
            fallback = self.repair_fallback_model_name
            models = [self.model_name, fallback] if fallback else [self.model_name]
            last_error = None
            for model_index, model in enumerate(models):
                if not _gemini_model_available(model):
                    continue
                if self.model_health.skip(model, self.model_name, fallback, observe):
                    continue
                if self._rescue_calls_remaining <= 0:
                    raise RuntimeError("Transcription split recovery call budget exhausted; retry resumes saved clips.")
                self._rescue_calls_remaining -= 1
                try:
                    raw = _gemini_generate_json(client, types, model=model, contents=[
                        f"Transcribe ALL speech in this {duration:.3f} second Magic podcast clip, including the end. "
                        "Preserve card names, prices and speakers. Use explicit MM:SS.mmm strings relative to this clip, "
                        "starting at 00:00.000. Keep timestamps aligned to the audible speech; do not compress or summarize.",
                        types.Part.from_bytes(data=audio.read_bytes(), mime_type="audio/mpeg")],
                        schema=_clock_transcript_schema(), observer=observe, allow_schema_fallback=False)
                    try:
                        checked = clock_string_segments(raw)
                    except ValueError:
                        self._reject_timing_payload(episode, 0, depth, model, raw,
                                                    {"clip_seconds": duration, "reason": "invalid_clock_format"}, observe)
                    clocks = [(float(s["start"]), float(s["end"])) for s in checked.get("segments", [])]
                    if clocks and 0 <= clocks[-1][0] < duration < clocks[-1][1] <= duration + 1.0:
                        checked["segments"][-1]["end"] = duration
                        checked["_clip_end_trim"] = clocks[-1][1] - duration
                        observe("clip_end_trimmed", model=model, overrun_seconds=checked["_clip_end_trim"], clip_seconds=duration)
                        clocks[-1] = (clocks[-1][0], duration)
                    invalid = sum(not (math.isfinite(a) and math.isfinite(b) and 0 <= a <= b <= duration) for a,b in clocks)
                    backward = sum(clocks[i][0] < clocks[i-1][0] - 10 for i in range(1,len(clocks)))
                    missing = missing_recommendation_content(checked)
                    if not clocks or invalid or backward or missing or suspect_timing_chunks(checked, duration):
                        self._reject_timing_payload(episode, 0, depth, model, raw,
                            {"clip_seconds": duration, "invalid_bounds": invalid, "backward_jumps": backward,
                             "segment_count": len(clocks), "missing_recommendation_windows": missing}, observe)
                    checked["_timing_adjustments"] = int(checked.get("_clip_end_trim", 0) > 1.0)
                    self.model_health.succeeded(model)
                    self._save_chunk_checkpoint(episode, 0, 1, fingerprint, checked, model, 0, "-adaptive-" + hashlib.sha256(fingerprint.encode()).hexdigest()[:16])
                    return checked, model
                except GeminiMalformedJSONError:
                    if depth >= 2:
                        raise
                    self._save_chunk_checkpoint(episode, 0, 1, fingerprint, {"split_planned": True}, model, 0, "-adaptive-" + hashlib.sha256(fingerprint.encode()).hexdigest()[:16])
                    break
                except Exception as exc:
                    self.model_health.failed(model, exc, observe)
                    if not _is_transient_gemini_error(exc):
                        raise
                    last_error = exc
                    _gemini_model_available(model, exc)  # Quota/shared stops are terminal.
                    if model_index + 1 == len(models):
                        raise
            else:
                if last_error is not None:
                    raise last_error
                from .capacity import CapacityStopped
                raise CapacityStopped("Shared capacity stop: all repair models are unavailable.", scope="model")
        observe("repair_clip_subdivided", clip_seconds=duration, depth=depth, child_count=2)
        payloads, models = [], []
        for part in range(2):
            child = audio.with_name(audio.stem + f"-refined-{part}.mp3")
            try:
                result = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(audio),
                    "-ss", str(part * duration / 2), "-t", str(duration / 2), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k", str(child)],
                    capture_output=True, text=True, timeout=180)
                if result.returncode or not child.exists():
                    raise RuntimeError("ffmpeg failed preparing refined repair clip.")
                item, model = self._repair_clip(client, types, episode, child, duration / 2,
                                               fingerprint + f":half:{part}", depth + 1, observe)
                item = deepcopy(item)
                for segment in item["segments"]:
                    segment["start"] += part * duration / 2
                    segment["end"] += part * duration / 2
                payloads.append(item)
                models.append(model)
            finally:
                child.unlink(missing_ok=True)
        payload = {"text": "\n".join(p.get("text", "") for p in payloads),
                   "segments": [s for p in payloads for s in p["segments"]],
                   "_clip_end_trim": sum(p.get("_clip_end_trim", 0) for p in payloads),
                   "_timing_adjustments": sum(p.get("_timing_adjustments", int(p.get("_clip_end_trim", 0) > 1.0)) for p in payloads)}
        model = " + ".join(dict.fromkeys(models))
        self._save_chunk_checkpoint(episode, 0, 1, fingerprint, payload, model, 0, "-adaptive-" + hashlib.sha256(fingerprint.encode()).hexdigest()[:16])
        return payload, model

    def repair(self, episode: EpisodeCandidate, audio_files: list[Path]) -> dict[str, Any]:
        # Isolate repair checkpoints from failed full-chunk responses and avoid
        # repeating the 15-minute request that already produced bad clocks.
        from copy import copy
        worker = copy(self)
        worker.force_split = True
        return worker.transcribe(episode, audio_files)

    def transcribe(self, episode: EpisodeCandidate, audio_files: list[Path]) -> dict[str, Any]:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is required for Gemini live transcription.")
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=int(self.request_timeout_seconds * 1000), retry_options={"attempts": 1}),
        )
        segments: list[dict[str, Any]] = []
        timing_adjustments = 0
        timing_adjustment_chunks = []
        texts: list[str] = []
        usage: list[dict[str, Any]] = []
        used_models: list[str] = []
        episode_context = f"Episode title: {episode.title}."
        if episode.description:
            episode_context += f" Show notes: {episode.description[:1500]}"
        prompt = (
            f"Transcribe this {episode.source_name} Magic: The Gathering podcast audio chunk. Return JSON only. "
            f"{episode_context} "
            "Use explicit MM:SS.mmm clock strings relative to this chunk for start and end. "
            "Reset each chunk to 00:00.000; eleven minutes eleven seconds is 11:11.000, never 11.11 or 1111. "
            "Include speaker labels when they are obvious; otherwise use null. "
            "Keep card names and price phrases as spoken."
        )
        fingerprint = self._checkpoint_fingerprint(episode, audio_files, prompt)
        if getattr(self, "force_split", False):
            fingerprint += ":timing-coverage-quarter-v4-clock-strings"
        # Each original chunk may be split once. A separate call budget bounds
        # the whole invocation; cached parent chunks and halves cost no calls.
        self._rescue_calls_remaining = self.rescue_call_limit
        observer = getattr(self, "audit_callback", None)
        for index, path in enumerate(audio_files):
            started = time.monotonic()
            checkpoint = self._load_chunk_checkpoint(episode, index, len(audio_files), fingerprint)
            # Rebuild a legacy repair aggregate from its validated child clips;
            # older parents counted endpoint rounding as unresolved timing.
            # Unadjusted parents remain directly reusable.
            if checkpoint and getattr(self, "force_split", False) and checkpoint[0].get("timing_adjustments"):
                checkpoint = None
            checkpoint_reused = checkpoint is not None
            if checkpoint is not None:
                payload, used_model, request_seconds = checkpoint
                print(f"Reusing private transcription checkpoint for chunk {index + 1}/{len(audio_files)}.")
                if observer:
                    observer("checkpoint_reused", chunk=index + 1, model=used_model)
            else:
                try:
                    directory = self._checkpoint_dir(episode)
                    plan_path = directory / f"chunk-{index:03d}-split.json" if directory else None
                    from .utils import load_json
                    split_planned = bool(plan_path and load_json(plan_path, {}).get("fingerprint") == fingerprint)
                    if split_planned or getattr(self, "force_split", False):
                        payload, used_model = self._rescue_chunk(client, types, episode, path, index, len(audio_files), fingerprint, prompt)
                    else:
                        original_observer = getattr(self, "audit_callback", None)
                        try:
                            if observer:
                                self.audit_callback = lambda event, **details: observer(event, chunk=index + 1, stage="transcribing", **details)
                            payload, used_model = self._transcribe_chunk(
                                client, types, contents=[prompt, types.Part.from_bytes(data=path.read_bytes(), mime_type="audio/mpeg")],
                                episode=episode, index=index, fingerprint=fingerprint,
                            )
                        except Exception as exc:
                            if "MAX_TOKENS" not in str(exc):
                                raise
                            if observer:
                                observer("chunk_split", chunk=index + 1, reason="MAX_TOKENS", additional_call_cap=min(4, self._rescue_calls_remaining),
                                         remaining_transcription_rescue_calls=self._rescue_calls_remaining)
                            self.audit_callback = original_observer
                            payload, used_model = self._rescue_chunk(client, types, episode, path, index, len(audio_files), fingerprint, prompt)
                        finally:
                            self.audit_callback = original_observer
                except Exception as exc:
                    elapsed = time.monotonic() - started
                    raise RuntimeError(
                        f"Gemini transcription chunk {index + 1}/{len(audio_files)} failed "
                        f"after {elapsed:.1f}s: {type(exc).__name__}: {exc}"
                    ) from exc
                request_seconds = round(time.monotonic() - started, 3)
                self._save_chunk_checkpoint(
                    episode, index, len(audio_files), fingerprint, payload, used_model, request_seconds,
                )
            prior_adjustments = timing_adjustments
            timing_adjustments += int(payload.get("timing_adjustments", 0))
            chunk_usage = payload.pop("_usage", None)
            used_models.append(used_model)
            usage.append({
                "chunk": index + 1,
                "chunk_count": len(audio_files),
                "model": used_model,
                "audio_seconds": min(
                    self.chunk_seconds,
                    max(0, (episode.duration_seconds or len(audio_files) * self.chunk_seconds) - index * self.chunk_seconds),
                ),
                "request_seconds": request_seconds,
                "checkpoint_reused": checkpoint_reused,
                "provider_usage": chunk_usage,
            })
            offset = index * self.chunk_seconds
            from .transcript_timing import normalize_integer_clock
            payload = normalize_integer_clock(payload, self.chunk_seconds)
            if payload.get("clock_encoding_repaired") and observer:
                observer("chunk_clock_normalized", chunk=index + 1, encoding="MMSS")
            texts.append(str(payload.get("text", "")))
            for segment in payload.get("segments", []):
                segment = dict(segment)
                relative_start = float(segment.get("start", 0))
                relative_end = float(segment.get("end", relative_start))
                bounded_start = min(max(relative_start, 0.0), float(self.chunk_seconds))
                bounded_end = min(max(relative_end, bounded_start), float(self.chunk_seconds))
                if bounded_start != relative_start or bounded_end != relative_end:
                    timing_adjustments += 1
                segment["start"] = bounded_start + offset
                segment["end"] = bounded_end + offset
                segment["sequence"] = len(segments)
                if segment.get("speaker"):
                    segment["speaker"] = str(segment["speaker"])
                segments.append(segment)
            if timing_adjustments > prior_adjustments:
                timing_adjustment_chunks.append(index)
        segments.sort(key=lambda item: item["start"])
        distinct_models = list(dict.fromkeys(used_models))
        return {
            "synthetic": False,
            "provider": "Gemini",
            "model": " + ".join(distinct_models),
            "models": distinct_models,
            "text": "\n".join(texts),
            "segments": segments,
            "chunk_count": len(audio_files),
            "duration_seconds": episode.duration_seconds,
            "usage": usage,
            "timing_adjustments": timing_adjustments,
            "timing_adjustment_chunks": timing_adjustment_chunks,
        }


class ProviderFallbackTranscriber:
    """Retry a transient primary-provider failure with a second provider in the same episode attempt."""

    def __init__(self, primary: Any, fallback: Any) -> None:
        self.primary = primary
        self.fallback = fallback

    def transcribe(self, episode: EpisodeCandidate, audio_files: list[Path]) -> dict[str, Any]:
        try:
            return self.primary.transcribe(episode, audio_files)
        except Exception as primary_error:
            if not _is_transient_gemini_error(primary_error):
                raise
            try:
                transcript = self.fallback.transcribe(episode, audio_files)
            except Exception as fallback_error:
                raise RuntimeError(
                    "Transcription providers exhausted after transient primary failure: "
                    f"primary={type(primary_error).__name__}: {primary_error}; "
                    f"fallback={type(fallback_error).__name__}: {fallback_error}"
                ) from fallback_error
            transcript["provider_fallback"] = {
                "used": True,
                "primary_provider": "Gemini",
                "fallback_provider": transcript.get("provider", "OpenAI"),
                "primary_error": str(primary_error)[:1000],
            }
            return transcript


EXTRACTION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["recommendations", "review_reason"],
    "properties": {
        "review_reason": {"type": ["string", "null"]},
        "recommendations": {
            "type": "array",
            "items": {
                "type": "object", "additionalProperties": False,
                "required": ["card", "printing", "printing_certainty", "foil", "hosts", "recommendation", "mentioned_price", "entry_target", "hold", "exit_target", "reasoning", "caveats", "confidence", "start_seconds", "end_seconds", "evidence_excerpt", "review_status", "review_reason"],
                "properties": {
                    "card": {"type": "string"}, "printing": {"type": ["string", "null"]},
                    "printing_certainty": {"type": ["string", "null"], "enum": ["confirmed", "likely", "ambiguous", None]},
                    "foil": {"type": ["boolean", "null"]}, "hosts": {"type": "array", "items": {"type": "string"}},
                    "recommendation": {"type": "string"}, "mentioned_price": {"type": ["string", "null"]},
                    "entry_target": {"$ref": "#/$defs/target"}, "hold": {"type": ["string", "null"]},
                    "exit_target": {"$ref": "#/$defs/target"}, "reasoning": {"type": "array", "items": {"type": "string"}},
                    "caveats": {"type": "array", "items": {"type": "string"}},
                    "confidence": {"type": ["string", "null"], "enum": ["low", "medium", "high", None]},
                    "start_seconds": {"type": "integer"}, "end_seconds": {"type": ["integer", "null"]},
                    "evidence_excerpt": {"type": "string"},
                    "review_status": {"type": "string", "enum": ["approved", "pending", "needs_review"]},
                    "review_reason": {"type": ["string", "null"]},
                },
            },
        },
    },
    "$defs": {"target": {"type": ["object", "null"], "additionalProperties": False, "required": ["raw", "currency", "minimum", "maximum"], "properties": {"raw": {"type": "string"}, "currency": {"type": ["string", "null"]}, "minimum": {"type": ["number", "null"]}, "maximum": {"type": ["number", "null"]}}}},
}


def extraction_evidence(transcript: dict[str, Any], section: dict[str, Any]) -> str:
    """Keep introductions and nearby variant details without expanding pick scope."""
    segments = transcript.get("segments", [])
    end = section.get("end_seconds") or 0
    return json.dumps({
        "recommendation_segments": section.pop("segments"),
        "context_only": {
            "introduction": [s for s in segments if 0 <= float(s.get("start", 0)) < 90],
            "after_section": [s for s in segments if end <= float(s.get("start", 0)) < end + 45],
        },
    }, ensure_ascii=False)


METADATA_INSTRUCTIONS = (
    " Context-only segments may clarify speakers or printings of recommendations already inside the section; "
    "never extract additional picks from context. Capture spoken set/drop names, bonus-card descriptions, "
    "artists and treatments together in printing when they identify the recommended version. "
    "Use explicit named handoffs or consistent named speaker labels for pick hosts. "
    "An introduction identifies participants, not who recommended each card; never assign all participants "
    "to every pick or infer attribution from alternating turns alone."
)


class OpenAIExtractor:
    def __init__(self, model_name: str, card_glossary: str = "", quality_policy: bool = True) -> None:
        self.model_name = model_name
        self.card_glossary = card_glossary
        self.quality_policy = quality_policy

    def extract(self, episode: EpisodeCandidate, transcript: dict[str, Any]) -> dict[str, Any]:
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY is required for live extraction.")
        section = locate_recommendation_section(
            transcript.get("segments", []), episode.extraction_profile,
            title=episode.title, description=episode.description or "",
        )
        if not section["located"]:
            return {"section": {key: value for key, value in section.items() if key != "segments"}, "recommendations": [], "review_reason": section["review_reason"]}
        from openai import OpenAI
        client = OpenAI()
        evidence = extraction_evidence(transcript, section)
        instructions = (
            f"Extract only explicit {episode.source_name} recommendations from the supplied timestamped {section['label']} section. "
            f"The episode is titled {episode.title!r}. The deterministic boundary signals are "
            f"start={section.get('start_signal')!r} and end={section.get('end_signal')!r}. "
            "Never add finance opinions or infer unsupported cards, printings, speakers, prices, targets, foil status, or confidence. "
            "Unknown values must be null. Preserve original price wording in target.raw. Every pick needs a timestamp and a short evidence excerpt (max 30 words). "
            "Merge duplicate discussion of the same card unless distinct printings are clearly recommended. "
            "Distinguish uncertainty in extraction from uncertainty expressed by the source. "
            "For an explicit recommendation, record host disagreement, reprint risk and conditional prices in caveats "
            "and targets; those alone do not require needs_review. "
            "Mark unclear audible identity, unsupported recommendation intent, conflicting variant-price association "
            "or incomplete evidence needs_review. Do not turn market commentary into a buy. "
            "A name unfamiliar to you is not proof it is nonexistent or from another game; preserve audible spelling "
            "and state the specific uncertainty without inventing a replacement. "
            "An unknown optional printing can be null when card-level recommendation evidence is unambiguous."
        )
        instructions += METADATA_INSTRUCTIONS
        if self.card_glossary:
            instructions += " Candidate Magic names supplied by the operator for spelling assistance only: " + self.card_glossary
        response = client.responses.create(
            model=self.model_name,
            input=[{"role": "system", "content": instructions}, {"role": "user", "content": evidence}],
            text={"format": {"type": "json_schema", "name": "cards_to_watch", "schema": EXTRACTION_SCHEMA, "strict": True}},
        )
        result = json.loads(response.output_text)
        usage = getattr(response, "usage", None)
        result["_usage"] = usage.model_dump() if hasattr(usage, "model_dump") else (dict(usage) if usage else None)
        result["section"] = section
        return assess_extraction_quality(episode, transcript, result) if self.quality_policy else result


class GeminiExtractor:
    def __init__(
        self, model_name: str, card_glossary: str = "", request_timeout_seconds: float = 300.0,
        fallback_model_name: str | None = None, transient_retries: int = 1,
        retry_delay_seconds: float = 30.0,
        quality_policy: bool = True,
    ) -> None:
        self.model_name = model_name
        self.card_glossary = card_glossary
        self.quality_policy = quality_policy
        self.request_timeout_seconds = max(1.0, request_timeout_seconds)
        self.fallback_model_name = fallback_model_name if fallback_model_name != model_name else None
        self.transient_retries = max(0, transient_retries)
        self.retry_delay_seconds = max(0.0, retry_delay_seconds)
        self.model_health = GeminiModelHealth()

    def _generate(self, client: Any, types: Any, contents: list[Any]) -> tuple[dict[str, Any], str]:
        models = [self.model_name]
        if self.fallback_model_name:
            models.append(self.fallback_model_name)
        transient_errors: list[str] = []
        last_error: Exception | None = None
        for model_index, model in enumerate(models):
            observer = getattr(self, "audit_callback", None)
            if not _gemini_model_available(model):
                continue
            if self.model_health.skip(model, self.model_name, self.fallback_model_name, observer):
                continue
            attempts = 1 + self.transient_retries if model_index == 0 else 1
            for attempt in range(attempts):
                try:
                    payload = _gemini_generate_json(
                        client, types, model=model, contents=contents,
                        schema=_inline_json_schema_refs(EXTRACTION_SCHEMA),
                        observer=getattr(self, "audit_callback", None),
                    )
                    self.model_health.succeeded(model)
                    return payload, model
                except Exception as exc:
                    if not _is_transient_gemini_error(exc):
                        raise
                    self.model_health.failed(model, exc, observer)
                    last_error = exc
                    transient_errors.append(f"{model} attempt {attempt + 1}: {type(exc).__name__}: {exc}")
                    if not _gemini_model_available(model, exc):
                        if model_index + 1 < len(models):
                            break
                        raise
                    if _is_gemini_quota_error(exc):
                        break
                    if self.fallback_model_name and self.model_health.failures.get(model, 0) >= 2:
                        break
                    if attempt + 1 < attempts and self.retry_delay_seconds:
                        time.sleep(self.retry_delay_seconds * (2 ** attempt))
        if last_error is None:
            from .capacity import CapacityStopped
            raise CapacityStopped("Shared capacity stop: all configured models are unavailable.", scope="model")
        details = "; ".join(transient_errors)
        raise RuntimeError(f"Gemini extraction models exhausted after transient errors: {details}") from last_error

    def extract(self, episode: EpisodeCandidate, transcript: dict[str, Any]) -> dict[str, Any]:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is required for Gemini live extraction.")
        section = locate_recommendation_section(
            transcript.get("segments", []), episode.extraction_profile,
            title=episode.title, description=episode.description or "",
        )
        if not section["located"]:
            return {"section": {key: value for key, value in section.items() if key != "segments"}, "recommendations": [], "review_reason": section["review_reason"]}
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=int(self.request_timeout_seconds * 1000), retry_options={"attempts": 1}),
        )
        evidence = extraction_evidence(transcript, section)
        instructions = (
            f"Extract only explicit {episode.source_name} recommendations from the supplied timestamped {section['label']} section. "
            f"The episode is titled {episode.title!r}. The deterministic boundary signals are "
            f"start={section.get('start_signal')!r} and end={section.get('end_signal')!r}. "
            "Never add finance opinions or infer unsupported cards, printings, speakers, prices, targets, foil status, or confidence. "
            "Unknown values must be null. Preserve original price wording in target.raw. Every pick needs a timestamp and a short evidence excerpt of 30 words or fewer. "
            "Merge duplicate discussion of the same card unless distinct printings are clearly recommended. "
            "Distinguish uncertainty in extraction from uncertainty expressed by the source. "
            "For an explicit recommendation, record host disagreement, reprint risk and conditional prices in caveats "
            "and targets; those alone do not require needs_review. "
            "Mark unclear audible identity, unsupported recommendation intent, conflicting variant-price association "
            "or incomplete evidence needs_review. Do not turn market commentary into a buy. "
            "A name unfamiliar to you is not proof it is nonexistent or from another game; preserve audible spelling "
            "and state the specific uncertainty without inventing a replacement. "
            "An unknown optional printing can be null when card-level recommendation evidence is unambiguous."
            " "
            "Return JSON that exactly matches the supplied schema."
            " For sealed-product recommendations, preserve the spoken set and product names; do not substitute a different familiar product."
        )
        instructions += METADATA_INSTRUCTIONS
        if self.card_glossary:
            instructions += " Candidate Magic names supplied by the operator for spelling assistance only: " + self.card_glossary
        result, used_model = self._generate(client, types, [instructions, evidence])
        result["_extraction_model"] = used_model
        result["section"] = section
        return assess_extraction_quality(episode, transcript, result) if self.quality_policy else result


def production_adapters(settings: Settings) -> tuple[Any, Any, Any, Any, Any]:
    provider = settings.ai_provider.lower()
    if provider not in {"openai", "gemini"}:
        raise ValueError("FFW_AI_PROVIDER must be 'openai' or 'gemini'.")
    provider_fallback = (settings.transcription_provider_fallback or "").lower()
    if provider_fallback not in {"", "openai"}:
        raise ValueError("FFW_TRANSCRIPTION_PROVIDER_FALLBACK must be empty or 'openai'.")
    transcriber: Any
    extractor: Any
    if provider == "gemini":
        gemini_transcriber = GeminiTranscriber(
            settings.transcription_model,
            settings.audio_chunk_seconds,
            settings.transcription_fallback_model,
            settings.gemini_transient_retries,
            settings.gemini_retry_delay_seconds,
            settings.gemini_request_timeout_seconds,
            settings.work_dir / "chunk-checkpoints",
            repair_fallback_model_name=settings.repair_fallback_model,
        )
        transcriber = gemini_transcriber
        if provider_fallback == "openai" and os.getenv("OPENAI_API_KEY"):
            transcriber = ProviderFallbackTranscriber(
                gemini_transcriber,
                OpenAITranscriber(settings.openai_transcription_model, settings.audio_chunk_seconds),
            )
        extractor = GeminiExtractor(
            settings.extraction_model, settings.card_glossary, settings.gemini_request_timeout_seconds,
            settings.extraction_fallback_model or settings.transcription_fallback_model,
            settings.gemini_transient_retries, settings.gemini_retry_delay_seconds,
        )
    else:
        transcriber = OpenAITranscriber(settings.transcription_model, settings.audio_chunk_seconds)
        extractor = OpenAIExtractor(settings.extraction_model, settings.card_glossary)
    sources: list[LiveFeedSource] = []
    if "mtg-fast-finance" in settings.enabled_sources:
        sources.append(LiveFeedSource(settings.feed_url))
    if "brainstorm-brewery" in settings.enabled_sources:
        sources.append(LiveFeedSource(
            settings.brainstorm_feed_url,
            source_id="brainstorm-brewery", source_name="Brainstorm Brewery",
            source_url="https://brainstormbrewery.com/", extraction_profile="brainstorm_brewery",
            namespace_guid=True,
        ))
    if not sources:
        raise ValueError("FFW_ENABLED_SOURCES must contain mtg-fast-finance and/or brainstorm-brewery.")
    return (
        CombinedFeedSource(sources),
        StreamingDownloader(settings.max_audio_bytes, settings.download_timeout_seconds),
        FfmpegAudioProcessor(settings.audio_chunk_seconds),
        transcriber,
        extractor,
    )
