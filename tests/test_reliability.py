from __future__ import annotations

import gzip
import json
import os
import sys
import textwrap
import types
import unittest
from dataclasses import replace
from datetime import timezone
from contextlib import chdir, contextmanager
from pathlib import Path
from unittest.mock import Mock, patch

from ffw.audit import AttemptJournal, main as finalize_audit
from ffw.config import PROMPT_VERSION, TRANSCRIPTION_PROMPT_VERSION, Settings
from ffw.models import EpisodeCandidate
from ffw.pipeline import Pipeline, classify_failure
from ffw.production import GeminiExtractor, GeminiMalformedJSONError, GeminiModelHealth, GeminiTranscriber, _gemini_generate_json
from ffw.utils import atomic_write_json, atomic_write_text, load_json
from ffw.validation import validate_archive
from tests.workspace import workspace_temp


def candidate() -> EpisodeCandidate:
    return EpisodeCandidate("real-guid", 520, "MTGFF 520", "2026-10-01T00:00:00Z",
                            "https://example.test/audio.mp3", "https://example.test/520", [], duration_seconds=1800)


@contextmanager
def fake_sdk():
    genai = types.ModuleType("google.genai")
    genai.Client = lambda **kwargs: object()
    genai.types = types.SimpleNamespace(
        HttpOptions=lambda **kwargs: kwargs,
        Part=types.SimpleNamespace(from_bytes=lambda **kwargs: kwargs),
    )
    google = types.ModuleType("google")
    google.genai = genai
    with patch.dict(sys.modules, {"google": google, "google.genai": genai}), patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
        yield genai.types


class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.root = workspace_temp(self)
        self.settings = Settings(self.root, self.root / "archive", self.root / "state/episodes.json", self.root / ".ffw-work")

    @staticmethod
    def media(command, **kwargs):
        if command[0] == "ffprobe":
            return types.SimpleNamespace(returncode=0, stdout="100", stderr="")
        Path(command[-1]).write_bytes(b"fake audio")
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    def transcriber(self):
        return GeminiTranscriber("primary", 900, fallback_model_name="fallback", transient_retries=1,
                                 retry_delay_seconds=0, checkpoint_root=self.root / "checkpoints")

    def test_shared_cooldown_keeps_original_503_without_sleep_or_redundant_retry(self):
        client = types.SimpleNamespace(models=types.SimpleNamespace(generate_content=Mock(
            side_effect=RuntimeError("503 UNAVAILABLE: model experiencing high demand"))))
        sdk = types.SimpleNamespace(GenerateContentConfig=lambda **kwargs: kwargs)
        for adapter in (GeminiTranscriber("primary", 900, transient_retries=1), GeminiExtractor("primary", transient_retries=1)):
            ledger = self.root / (type(adapter).__name__ + "-capacity.json")
            with patch.dict(os.environ, {"FFW_CAPACITY_PATH": str(ledger), "FFW_OPTIONAL_WORK": "false"}), patch("ffw.production.time.sleep") as sleep:
                method = adapter._transcribe_chunk if isinstance(adapter, GeminiTranscriber) else adapter._generate
                client.models.generate_content.reset_mock()
                with self.assertRaisesRegex(RuntimeError, "503 UNAVAILABLE"):
                    method(client, sdk, [])
                self.assertEqual(1, client.models.generate_content.call_count)
                sleep.assert_not_called()
                self.assertEqual(("transient_provider", True, True), classify_failure("503 UNAVAILABLE"))

    def test_transcription_schema_requires_unambiguous_clock_strings(self):
        with patch("ffw.production._gemini_generate_json", return_value={"segments": []}) as generate:
            self.transcriber()._transcribe_chunk(object(), object(), [])
        fields = generate.call_args.kwargs["schema"]["properties"]["segments"]["items"]["properties"]
        for field in ("start", "end"):
            self.assertEqual("string", fields[field]["type"])
            self.assertIn("pattern", fields[field])

    def test_initial_transcription_converts_clock_strings_to_elapsed_seconds(self):
        with patch("ffw.production._gemini_generate_json", return_value={
            "segments": [{"start": "11:11.000", "end": "11:12.500", "text": "speech"}]
        }):
            payload, _ = self.transcriber()._transcribe_chunk(object(), object(), [])
        self.assertEqual(671, payload["segments"][0]["start"])
        self.assertEqual(672.5, payload["segments"][0]["end"])

    def test_incomplete_body_retries_and_falls_back(self):
        error = RuntimeError("peer closed connection without sending complete message body (incomplete chunked read)")
        with patch("ffw.production._gemini_generate_json", side_effect=[error, error, {"text": "ok"}]) as generate:
            payload, model = self.transcriber()._transcribe_chunk(object(), object(), [])
        self.assertEqual("fallback", model)
        self.assertEqual(3, generate.call_count)
        self.assertEqual(("transient_provider", True, True), classify_failure(str(error)))

    def test_typed_transport_error_without_matching_message_retries(self):
        class TransportError(Exception):
            pass
        with patch.dict(sys.modules, {"httpx": types.SimpleNamespace(TransportError=TransportError)}), patch(
            "ffw.production._gemini_generate_json", side_effect=[TransportError("opaque"), {"text": "ok"}]
        ) as generate:
            self.transcriber()._transcribe_chunk(object(), object(), [])
        self.assertEqual(2, generate.call_count)

    def test_composite_provider_and_output_failure_stops_batch(self):
        self.assertEqual(("transient_provider", True, True),
                         classify_failure("primary: 503 UNAVAILABLE; fallback: malformed JSON MAX_TOKENS"))

    def test_max_tokens_skips_identical_primary_retry(self):
        with patch("ffw.production._gemini_generate_json",
                   side_effect=[GeminiMalformedJSONError("MAX_TOKENS"), {"text": "ok"}]) as generate:
            self.transcriber()._transcribe_chunk(object(), object(), [])
        self.assertEqual(["primary", "fallback"], [call.kwargs["model"] for call in generate.call_args_list])

    def test_failed_generation_records_usage_not_response_body(self):
        response = types.SimpleNamespace(text='{"private":"transcript text"}',
                                         candidates=[types.SimpleNamespace(finish_reason="MAX_TOKENS")],
                                         usage_metadata={"candidates_token_count": 8000})
        client = types.SimpleNamespace(models=types.SimpleNamespace(generate_content=lambda **kwargs: response))
        config = types.SimpleNamespace(GenerateContentConfig=lambda **kwargs: kwargs)
        events = []
        with self.assertRaises(GeminiMalformedJSONError):
            _gemini_generate_json(client, config, model="primary", contents=[], schema={},
                                  observer=lambda event, **details: events.append(details))
        self.assertEqual(8000, events[0]["provider_usage"]["candidates_token_count"])
        self.assertEqual("MAX_TOKENS", events[0]["finish_reason"])
        self.assertNotIn("transcript text", json.dumps(events))

    def test_rescue_offsets_and_resumes_successful_half(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        first = {"text": "first", "segments": [{"start": "00:01", "end": "00:02", "text": "first", "speaker": None}]}
        second = {"text": "second", "segments": [{"start": "00:03", "end": "00:04", "text": "second", "speaker": None}]}
        with fake_sdk() as sdk, patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=[first, RuntimeError("503"), RuntimeError("503")]
        ):
            with self.assertRaisesRegex(RuntimeError, "503"):
                transcriber._rescue_chunk(object(), sdk, candidate(), audio, 0, 2, "fingerprint", "prompt")
        with fake_sdk() as sdk, patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", return_value=second
        ) as generate:
            payload, _ = transcriber._rescue_chunk(object(), sdk, candidate(), audio, 0, 2, "fingerprint", "prompt")
        self.assertEqual(1, generate.call_count)
        self.assertFalse(generate.call_args.kwargs["allow_schema_fallback"])
        self.assertEqual([1, 53], [segment["start"] for segment in payload["segments"]])
        self.assertFalse((self.root / "chunk-rescue").exists())

    def test_split_repair_falls_back_and_bounds_half_clock(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        payload = {"text": "speech", "segments": [{"start": "00:01", "end": "00:40", "text": "speech"}]}
        with fake_sdk() as sdk, patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=[RuntimeError("503 UNAVAILABLE"), payload, payload]
        ) as generate:
            result, model = transcriber._rescue_chunk(object(), sdk, candidate(), audio, 0, 1, "new", "prompt")
        self.assertEqual(["primary", "fallback", "primary"], [c.kwargs["model"] for c in generate.call_args_list])
        self.assertEqual("fallback + primary", model)
        self.assertEqual([1, 51], [s["start"] for s in result["segments"]])
        self.assertEqual("string", generate.call_args.kwargs["schema"]["properties"]["segments"]["items"]["properties"]["end"]["type"])

    def test_timing_repair_starts_with_split_instead_of_full_request(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        with fake_sdk(), patch.object(transcriber, "_transcribe_chunk", side_effect=AssertionError("full request")), patch(
            "ffw.production.GeminiTranscriber._rescue_chunk", return_value=({"text": "ok", "segments": []}, "fallback")
        ) as rescue:
            transcriber.repair(candidate(), [audio])
        self.assertEqual(1, rescue.call_count)

    def test_multiple_truncated_chunks_recover_in_same_attempt(self):
        transcriber = self.transcriber()
        files = [self.root / f"chunk-{index}.mp3" for index in range(2)]
        for path in files:
            path.write_bytes(b"parent")
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch.object(
            transcriber, "_transcribe_chunk", side_effect=RuntimeError("MAX_TOKENS")
        ), patch("ffw.production._gemini_generate_json", return_value={"text": "ok", "segments": []}) as generate:
            transcript = transcriber.transcribe(candidate(), files)
        self.assertEqual(4, generate.call_count)
        self.assertEqual(2, transcript["chunk_count"])
        self.assertEqual([False, False], [item["checkpoint_reused"] for item in transcript["usage"]])

    def test_split_call_budget_retains_half_and_resumes_without_repeating_parent(self):
        transcriber = self.transcriber()
        transcriber.rescue_call_limit = 3
        files = [self.root / f"chunk-{index}.mp3" for index in range(2)]
        for path in files:
            path.write_bytes(b"parent")
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch.object(
            transcriber, "_transcribe_chunk", side_effect=RuntimeError("MAX_TOKENS")
        ), patch("ffw.production._gemini_generate_json", return_value={"text": "ok", "segments": []}) as generate:
            with self.assertRaisesRegex(RuntimeError, "chunk 2/2.*call budget exhausted"):
                transcriber.transcribe(candidate(), files)
        self.assertEqual(3, generate.call_count)
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch.object(
            transcriber, "_transcribe_chunk", side_effect=AssertionError("must reuse saved parent/split plan")
        ), patch("ffw.production._gemini_generate_json", return_value={"text": "last half", "segments": []}) as generate:
            transcript = transcriber.transcribe(candidate(), files)
        self.assertEqual(1, generate.call_count)
        self.assertTrue(transcript["usage"][0]["checkpoint_reused"])

    def test_primary_circuit_skips_later_chunks_repairs_and_extraction(self):
        transcriber = self.transcriber()
        extractor = GeminiExtractor("primary", fallback_model_name="fallback", retry_delay_seconds=0)
        extractor.model_health = transcriber.model_health
        events = []
        transcriber.audit_callback = lambda event, **details: events.append(event)
        payload = {"text": "speech", "segments": [{"start": "00:01.000", "end": "00:20.000", "text": "speech"}]}
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        with fake_sdk() as sdk, patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json",
            side_effect=[RuntimeError("503 UNAVAILABLE"), RuntimeError("503 UNAVAILABLE")] + [payload] * 7,
        ) as generate:
            transcriber._transcribe_chunk(object(), sdk, [])
            transcriber._transcribe_chunk(object(), sdk, [])
            transcriber.repair(candidate(), [audio])
            extractor._generate(object(), sdk, [])
        self.assertEqual(["primary", "primary"] + ["fallback"] * 7,
                         [c.kwargs["model"] for c in generate.call_args_list])
        self.assertIn("model_circuit_opened", events)
        self.assertIn("model_circuit_skipped", events)

    def test_timing_repair_uses_four_explicit_clock_clips_and_resumes_them(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        payload = {"text": "speech", "segments": [{"start": "00:01.000", "end": "00:20.000", "text": "speech"}]}
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *args, **kwargs: json.loads(json.dumps(payload))
        ) as generate:
            result = transcriber.repair(candidate(), [audio])
        self.assertEqual(4, generate.call_count)
        self.assertEqual([1, 26, 51, 76], [s["start"] for s in result["segments"]])
        for request in generate.call_args_list:
            field = request.kwargs["schema"]["properties"]["segments"]["items"]["properties"]["start"]
            self.assertEqual("string", field["type"])
            self.assertIn("pattern", field)
            self.assertNotIn("maximum", field)
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=AssertionError("saved repair must be reused")
        ):
            reused = transcriber.repair(candidate(), [audio])
        self.assertTrue(reused["usage"][0]["checkpoint_reused"])

    def test_bad_quarter_refines_once_and_reuses_children(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        bad = {"text": "speech", "segments": [{"start": "00:00.000", "end": "01:39.000", "text": "speech"}]}
        good = {"text": "speech", "segments": [{"start": "00:01.000", "end": "00:10.000", "text": "speech"}]}
        responses = [bad, good, good, good, good, good]
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *a, **kw: json.loads(json.dumps(responses.pop(0)))
        ) as generate:
            repaired = transcriber.repair(candidate(), [audio])
        self.assertEqual(6, generate.call_count)
        self.assertEqual(5, len(repaired["segments"]))
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=AssertionError("reuse validated repair")
        ):
            self.assertEqual(repaired["segments"], transcriber.repair(candidate(), [audio])["segments"])

    def test_adaptive_budget_stop_resumes_children_without_repeating_parent(self):
        transcriber = self.transcriber()
        transcriber.rescue_call_limit = 1
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        bad = {"text": "speech", "segments": [{"start": "00:00.000", "end": "01:39.000", "text": "speech"}]}
        good = {"text": "speech", "segments": [{"start": "00:01.000", "end": "00:10.000", "text": "speech"}]}
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", return_value=bad
        ) as generate:
            with self.assertRaisesRegex(RuntimeError, "call budget exhausted"):
                transcriber.repair(candidate(), [audio])
        self.assertEqual(1, generate.call_count)
        transcriber.rescue_call_limit = 8
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *a, **kw: json.loads(json.dumps(good))
        ) as generate:
            repaired = transcriber.repair(candidate(), [audio])
        self.assertEqual(5, generate.call_count)
        self.assertEqual(5, len(repaired["segments"]))

    def test_ordinary_clock_rejection_retains_private_payload_without_checkpointing(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"synthetic audio")
        payload = {"segments": [{"start": 1111, "end": "11:12.000", "text": "private sample"}]}
        events = []
        transcriber.audit_callback = lambda event, **details: events.append((event, details))
        episode = candidate()
        with fake_sdk(), patch("ffw.production._gemini_generate_json", return_value=payload) as generate:
            with self.assertRaisesRegex(RuntimeError, "expected explicit MM:SS"):
                transcriber.transcribe(episode, [audio])
        self.assertEqual(["primary", "primary", "fallback"],
                         [call.kwargs["model"] for call in generate.call_args_list])
        self.assertFalse(list((self.root / "checkpoints").rglob("*.json*")))
        self.assertNotIn("private sample", json.dumps(events))
        files = list((self.root / "transcripts").glob("rejected-*.json.gz"))
        self.assertEqual(2, len(files))
        models = set()
        for path in files:
            with gzip.open(path, "rt", encoding="utf-8") as source:
                saved = json.load(source)
            models.add(saved["model"])
            self.assertEqual(episode.guid, saved["episode_guid"])
            self.assertEqual(1, saved["metrics"]["chunk"])
            self.assertTrue(saved["metrics"]["fingerprint"])
            self.assertEqual("rejected_transcription_clock", saved["kind"])
            self.assertEqual(payload, saved["transcript"])
        self.assertEqual({"primary", "fallback"}, models)

    def test_rejected_repair_retains_private_payload_and_sanitized_metrics(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        payload = {"text": "private spoken content", "segments": [
            {"start": "00:01.000", "end": "01:39.000", "text": "private spoken content"}
        ]}
        events = []
        transcriber.audit_callback = lambda event, **details: events.append({"event": event, **details})
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *args, **kwargs: json.loads(json.dumps(payload))
        ):
            with self.assertRaisesRegex(RuntimeError, "split repair has missing segments or compressed timestamps"):
                transcriber.repair(candidate(), [audio])
        rejected = [e for e in events if e["event"] == "repair_timing_rejected"]
        self.assertEqual(3, len(rejected))
        self.assertEqual(1, rejected[0]["invalid_bounds"])
        self.assertNotIn("private spoken content", json.dumps(events))
        files = list((self.root / "transcripts").glob("rejected-*.json.gz"))
        self.assertEqual(3, len(files))
        with gzip.open(files[0], "rt", encoding="utf-8") as source:
            saved = json.load(source)
        self.assertEqual(payload, saved["transcript"])
        self.assertEqual("rejected_timing_repair", saved["kind"])

    def test_repair_trims_only_small_final_endpoint_drift_and_records_it(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        payload = {"text": "speech", "segments": [{"start": "00:20", "end": "00:25.750", "text": "speech"}]}
        events = []
        transcriber.audit_callback = lambda event, **details: events.append(event)
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *args, **kwargs: json.loads(json.dumps(payload))
        ):
            result = transcriber.repair(candidate(), [audio])
        self.assertEqual([25, 50, 75, 100], [s["end"] for s in result["segments"]])
        self.assertEqual(0, result["timing_adjustments"])
        self.assertEqual(4, events.count("clip_end_trimmed"))

    def test_subsecond_endpoint_rounding_does_not_taint_validated_repair(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        payload = {"text": "speech", "segments": [{"start": "00:20", "end": "00:25.398", "text": "speech"}]}
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *a, **kw: json.loads(json.dumps(payload))
        ):
            result = transcriber.repair(candidate(), [audio])
        self.assertEqual([25, 50, 75, 100], [s["end"] for s in result["segments"]])
        self.assertEqual(0, result["timing_adjustments"])
        self.assertEqual([], result["timing_adjustment_chunks"])

    def test_legacy_repair_parent_rebuilds_from_children_without_model_calls(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        payload = {"text": "speech", "segments": [{"start": "00:20", "end": "00:25.398", "text": "speech"}]}
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *a, **kw: json.loads(json.dumps(payload))
        ):
            transcriber.repair(candidate(), [audio])
        parent = transcriber._checkpoint_dir(candidate()) / "chunk-000.json"
        saved = load_json(parent)
        saved["payload"]["timing_adjustments"] = 4
        atomic_write_json(parent, saved)
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=AssertionError("reuse children")
        ):
            result = transcriber.repair(candidate(), [audio])
        self.assertEqual(0, result["timing_adjustments"])

    def test_cached_material_endpoint_drift_refines_only_affected_clip(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        payload = {"text": "speech", "segments": [{"start": "00:01", "end": "00:10", "text": "speech"}]}
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *a, **kw: json.loads(json.dumps(payload))
        ):
            transcriber.repair(candidate(), [audio])
        directory = transcriber._checkpoint_dir(candidate())
        parent = directory / "chunk-000.json"
        saved = load_json(parent)
        saved["payload"]["timing_adjustments"] = 1
        atomic_write_json(parent, saved)
        quarter = directory / "chunk-000-quarter-0.json"
        self.assertTrue(quarter.exists())
        saved = load_json(quarter)
        saved["payload"]["_clip_end_trim"] = 1.322
        saved["payload"]["_timing_adjustments"] = 1
        atomic_write_json(quarter, saved)
        adaptive = next(p for p in directory.glob("*adaptive*.json")
                        if load_json(p).get("fingerprint", "").endswith(":quarter:0"))
        saved = load_json(adaptive)
        saved["payload"]["_clip_end_trim"] = 1.322
        saved["payload"]["_timing_adjustments"] = 1
        atomic_write_json(adaptive, saved)
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
            "ffw.production._gemini_generate_json", side_effect=lambda *a, **kw: json.loads(json.dumps(payload))
        ) as generate:
            result = transcriber.repair(candidate(), [audio])
        self.assertEqual(2, generate.call_count)
        self.assertEqual(0, result["timing_adjustments"])
        self.assertEqual(5, len(result["segments"]))

    def test_repair_rejects_large_overrun_and_out_of_range_start(self):
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        for start, end in (("00:20", "00:29"), ("00:26", "00:27")):
            with self.subTest(start=start, end=end):
                transcriber = self.transcriber()
                payload = {"segments": [{"start": start, "end": end, "text": "speech"}]}
                with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch(
                    "ffw.production._gemini_generate_json", side_effect=lambda *args, **kwargs: json.loads(json.dumps(payload))
                ):
                    with self.assertRaisesRegex(RuntimeError, "split repair has missing segments or compressed timestamps"):
                        transcriber.repair(candidate(), [audio])

    def test_output_errors_do_not_open_availability_circuit(self):
        transcriber = self.transcriber()
        with patch("ffw.production._gemini_generate_json", side_effect=[
            GeminiMalformedJSONError("MAX_TOKENS"), {"text": "fallback"}, {"text": "primary recovered"},
        ]) as generate:
            transcriber._transcribe_chunk(object(), object(), [])
            transcriber._transcribe_chunk(object(), object(), [])
        self.assertEqual(["primary", "fallback", "primary"], [c.kwargs["model"] for c in generate.call_args_list])

    def test_optional_verification_keeps_ambiguity_when_model_circuit_is_open(self):
        from ffw.verification import GeminiPickVerifier
        verifier = GeminiPickVerifier("primary", 900, Mock())
        verifier.model_health.failed("primary", RuntimeError("503"))
        verifier.model_health.failed("primary", RuntimeError("503"))
        extraction = {"recommendations": [{"card": "Uncertain name", "review_status": "needs_review",
                                            "review_reason": "card name transcription"}]}
        with patch("ffw.verification._gemini_generate_json") as generate:
            self.assertIs(extraction, verifier.verify(candidate(), extraction, [Path("audio.mp3")]))
        generate.assert_not_called()
        self.assertEqual("needs_review", extraction["recommendations"][0]["review_status"])

    def test_pipeline_shares_circuit_and_resets_it_on_next_attempt(self):
        pipeline, item, _ = self.published()
        pipeline.transcriber.model_health = GeminiModelHealth()
        pipeline.extractor.model_health = GeminiModelHealth()
        observed = []
        original = pipeline.transcriber.transcribe
        def transcribe(*args):
            health = pipeline.transcriber.model_health
            self.assertIs(health, pipeline.extractor.model_health)
            self.assertEqual({}, health.failures)
            health.failed("primary", RuntimeError("503"))
            health.failed("primary", RuntimeError("503"))
            observed.append(health)
            return original(*args)
        with patch.object(pipeline.transcriber, "transcribe", side_effect=transcribe):
            pipeline.process_episode(item, force=True)
            pipeline.process_episode(item, force=True)
        self.assertEqual(2, len(observed))
        self.assertIsNot(observed[0], observed[1])

    def test_manual_timing_gate_quarantines_and_skips_legacy_retryable_record(self):
        pipeline = Pipeline.mock(self.settings)
        item = candidate()
        pipeline.feed = types.SimpleNamespace(episodes=lambda: [item])
        transcript = {"chunk_count": 5, "segments": [
            {"start": 900, "end": 1700, "text": "healthy second chunk"},
            {"start": 3600, "end": 4400, "text": "healthy fifth chunk"},
        ]}
        with patch.object(pipeline.transcriber, "transcribe", return_value=transcript):
            result = pipeline.process_episode(item)
        self.assertEqual("failed", result.status)
        error = pipeline.state.get(item.guid)["error"]
        self.assertEqual("manual_intervention", error["category"])
        self.assertFalse(error["retryable"])
        self.assertTrue(error["quarantined"])
        self.assertIsNone(error["next_retry_at"])
        # Existing production records predate the new category.
        pipeline.state.transition(item.guid, "failed", error={**error, "category": "unknown", "retryable": True})
        for policy in ("retry_then_next", "failed_only"):
            report = pipeline.select_candidates([item], policy=policy, limit=1)
            self.assertEqual([], report.selected)
            self.assertEqual(1, report.retry_exhausted)

    def test_low_pick_workflow_does_not_force_legacy_manual_timing_failure(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/reprocess-queue.yml").read_text(encoding="utf-8")
        step = workflow.split("      - name: Select one unconfirmed low-pick episode\n", 1)[1].split("      - name:", 1)[0]
        script = textwrap.dedent(step.split("<<'PY'\n", 1)[1].rsplit("          PY", 1)[0])
        atomic_write_json(self.root / "state/reprocess-queue.json", {"entries": []})
        base = {"source_id": "mtg-fast-finance", "pick_count": 0, "status": "failed", "attempt_count": 1}
        atomic_write_json(self.settings.state_file, {"episodes": {
            "manual": {**base, "error": {"retryable": True, "message": "Multiple chunks have suspect timing; manual review required before spending more calls."}},
            "recoverable": {**base, "error": {"retryable": True, "message": "503 UNAVAILABLE"}},
        }})
        output = self.root / "github-output"
        # Selection eligibility is independent of the production timezone;
        # Windows test installs need not have an IANA timezone database.
        with chdir(self.root), patch("zoneinfo.ZoneInfo", return_value=timezone.utc), patch.dict(
            os.environ, {"GITHUB_OUTPUT": str(output), "FFW_DAILY_LOW_PICK_REPROCESS_LIMIT": "2"}
        ):
            exec(compile(script, "low-pick-selection", "exec"), {})
        self.assertIn("guid=recoverable\n", output.read_text(encoding="utf-8"))
        self.assertEqual(["recoverable"], [entry["guid"] for entry in load_json(self.root / "state/reprocess-queue.json")["entries"]])

    def test_completed_split_parent_checkpoint_reused_on_next_attempt(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        with fake_sdk(), patch("ffw.production.subprocess.run", side_effect=self.media), patch.object(
            transcriber, "_transcribe_chunk", side_effect=RuntimeError("MAX_TOKENS")
        ), patch("ffw.production._gemini_generate_json", return_value={"text": "ok", "segments": []}):
            transcriber.transcribe(candidate(), [audio])
        with fake_sdk(), patch.object(transcriber, "_transcribe_chunk") as generate, patch.object(transcriber, "_rescue_chunk") as rescue:
            transcript = transcriber.transcribe(candidate(), [audio])
        generate.assert_not_called()
        rescue.assert_not_called()
        self.assertTrue(transcript["usage"][0]["checkpoint_reused"])

    def test_sdk_retries_disabled_so_application_owns_call_budget(self):
        transcriber = self.transcriber()
        audio = self.root / "chunk.mp3"
        audio.write_bytes(b"parent")
        with fake_sdk(), patch.object(sys.modules["google.genai"], "Client", return_value=object()) as client, patch.object(
            transcriber, "_transcribe_chunk", return_value=({"text": "ok", "segments": []}, "primary")
        ):
            transcriber.transcribe(candidate(), [audio])
        self.assertEqual({"attempts": 1}, client.call_args.kwargs["http_options"]["retry_options"])

    def published(self):
        pipeline = Pipeline.mock(self.settings)
        results = pipeline.run()
        result = next(item for item in results if item.status == "complete")
        item = next(item for item in pipeline.feed.episodes() if item.guid == result.guid)
        output = self.settings.archive_dir / result.output_directory
        return pipeline, item, output

    def test_exact_rerun_stops_before_download_when_a_saved_review_depends_on_the_extraction(self):
        from ffw.reviews import persist_review, review_expectation

        pipeline, item, output = self.published()
        summary = load_json(output / "summary.json")
        before = (output / "summary.json").read_bytes()
        state_before = self.settings.state_file.read_bytes()
        payload = {"schema_version": "1.1.0", "source_id": item.source_id, "episode_guid": item.guid,
                   "expected": review_expectation(summary), "expected_review_revision": None,
                   "decision": "correct_without_approval", "note": "Source-supported spelling correction.",
                   "operations": [{"action": "update", "pick_id": summary["recommendations"][0]["id"],
                                   "changes": {"card": "Corrected Card"}}]}
        review = persist_review(self.settings.archive_dir, self.root / "data" / "reviews", payload, actor="Test")
        review_before = review.read_bytes()
        with patch.object(pipeline.downloader, "download") as download:
            with self.assertRaisesRegex(ValueError, "saved review"):
                pipeline.run(force_guid=item.guid)
        download.assert_not_called()
        self.assertEqual(before, (output / "summary.json").read_bytes())
        self.assertEqual(state_before, self.settings.state_file.read_bytes())
        self.assertEqual(review_before, review.read_bytes())

    def test_inspected_non_speech_tail_allows_extraction_but_never_approval(self):
        import hashlib
        pipeline, item, output = self.published()
        extraction = pipeline.extractor.extract(item, {})
        item = replace(item, fixture={}, duration_seconds=1800)
        source = self.root / "exact-source.mp3"
        source.write_bytes(b"inspected source")
        record = {"episode_guid": item.guid, "audio_url": item.audio_url,
                  "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                  "chunk_index": 1, "start_seconds": 900, "end_seconds": 1800,
                  "method": "inspected_local_asr_and_vad_v1", "evidence_note": "No speech supported by local checks.",
                  "inspected_at": "2026-11-01"}
        atomic_write_json(self.root / "data/audio-dispositions" / (hashlib.sha256(item.guid.encode()).hexdigest()[:24] + ".json"), record)
        transcript = {"chunk_count": 2, "duration_seconds": 1800,
                      "segments": [{"start": 10, "end": 20, "text": "Existing recommendation discussion."}]}
        with patch.object(pipeline.downloader, "download", return_value=source), patch.object(
            pipeline.audio, "prepare", return_value=[self.root / "one.mp3", self.root / "two.mp3"]
        ), patch.object(pipeline.extractor, "extract", return_value=extraction), patch.object(
            pipeline.transcriber, "transcribe", return_value=transcript
        ) as transcribe, patch(
            "ffw.audio_dispositions.subprocess.run", return_value=types.SimpleNamespace(returncode=0, stdout="900")
        ):
            result = pipeline.process_episode(item, force=True)
        self.assertEqual(1, transcribe.call_count)
        self.assertEqual("needs_review", result.status)
        saved = load_json(output / "summary.json")
        self.assertIn("non-speech disposition", saved["processing"]["review_reason"])
        self.assertEqual([record], saved["processing"]["transcription"]["audio_dispositions"])

    def test_forced_reprocess_preserves_specific_printing_and_pick_ids(self):
        from copy import deepcopy
        pipeline, item, output = self.published()
        before = load_json(output / "summary.json")
        self.assertTrue(before["recommendations"][0]["printing"])
        candidate_output = {"section": deepcopy(before["section"]),
                            "recommendations": deepcopy(before["recommendations"])}
        candidate_output["recommendations"][0]["printing"] = None
        with patch.object(pipeline.extractor, "extract", return_value=candidate_output):
            result = pipeline.process_episode(item, force=True)
        after = load_json(output / "summary.json")
        self.assertEqual("needs_review", result.status)
        self.assertEqual(before["recommendations"], after["recommendations"])
        self.assertTrue(any(issue["code"] == "printing" for issue in after["processing"]["review_issues"]))

    def test_forced_timestamp_repair_retains_published_ids(self):
        pipeline, item, output = self.published()
        before = load_json(output / "summary.json")
        extraction = pipeline.extractor.extract(item, {})
        for pick in extraction["recommendations"]:
            pick["start_seconds"] += 1
        with patch.object(pipeline.extractor, "extract", return_value=extraction):
            pipeline.process_episode(item, force=True)
        after = load_json(output / "summary.json")
        self.assertEqual([p["id"] for p in before["recommendations"]], [p["id"] for p in after["recommendations"]])
        self.assertEqual(before["recommendations"][0]["start_seconds"] + 1, after["recommendations"][0]["start_seconds"])
        # process_episode writes episode outputs; Pipeline.run rebuilds catalogs
        # afterward. Stable IDs alone must not validate those stale timestamps.
        self.assertIn("catalog_field_drift", {issue.code for issue in validate_archive(self.settings.archive_dir, self.settings.state_file)})
        from ffw.archive import rebuild_catalog
        rebuild_catalog(self.settings.archive_dir, production=self.settings.mode == "live")
        self.assertEqual([], validate_archive(self.settings.archive_dir, self.settings.state_file))

    def test_compressed_transcript_retranscribes_only_matching_chunk(self):
        pipeline, item, _ = self.published()
        healthy = {"segments": [{"start": 600, "end": 650, "text": "A correctly timed recommendation."}]}
        compressed = {"segments": [{"start": i / 2, "end": i / 2 + .1, "text": "word " * 70} for i in range(50)]
                                  + [{"start": 900, "end": 900, "text": "Stale clipped boundary"}]}
        with patch.object(pipeline.transcriber, "transcribe", side_effect=[compressed, healthy]) as transcribe, patch.object(
            pipeline.extractor, "extract", wraps=pipeline.extractor.extract
        ) as extract:
            result = pipeline.process_episode(item, force=True)
        self.assertIn(result.status, {"complete", "needs_review"})
        self.assertEqual(2, transcribe.call_count)
        self.assertEqual(1, len(transcribe.call_args.args[1]))
        self.assertIn(":timing-repair-0", transcribe.call_args.args[0].guid)
        self.assertNotIn("Stale clipped boundary", [s["text"] for s in extract.call_args.args[1]["segments"]])

    def test_repair_of_only_affected_chunk_clears_historical_timing_warning(self):
        pipeline, item, output = self.published()
        transcript = {"timing_adjustments": 2, "timing_adjustment_chunks": [0],
                      "segments": [{"start": 10, "end": 20, "text": "speech"}]}
        repaired = {"timing_adjustments": 0, "segments": [{"start": 10, "end": 20, "text": "speech"}]}
        with patch.object(pipeline.transcriber, "transcribe", side_effect=[transcript, repaired]) as transcribe:
            result = pipeline.process_episode(item, force=True)
        self.assertEqual("complete", result.status)
        self.assertEqual(2, transcribe.call_count)
        self.assertNotIn("audio boundaries", str(load_json(output / "summary.json")["processing"].get("review_reason")))

    def test_quote_alignment_keeps_newly_recovered_recommendations(self):
        from copy import deepcopy
        pipeline, item, output = self.published()
        original = load_json(output / "summary.json")["recommendations"]
        extraction = pipeline.extractor.extract(item, {})
        extra = deepcopy(extraction["recommendations"][0])
        extra["card"] = "Newly Recovered Example"
        extraction["recommendations"].append(extra)
        transcript = {"segments": [], "timing_repairs": [{"chunk": 1, "validated_audio": True}]}
        with patch.object(pipeline.transcriber, "transcribe", return_value=transcript), patch.object(
            pipeline.extractor, "extract", return_value=extraction
        ), patch("ffw.transcript_timing.align_published_quotes", return_value=deepcopy(original)):
            pipeline.process_episode(item, force=True)
        after = load_json(output / "summary.json")["recommendations"]
        self.assertEqual(len(original) + 1, len(after))
        self.assertIn("Newly Recovered Example", [p["card"] for p in after])

    def test_aligned_old_foil_survives_new_complete_extraction(self):
        from copy import deepcopy
        pipeline, item, output = self.published()
        original = load_json(output / "summary.json")["recommendations"]
        extraction = pipeline.extractor.extract(item, {})
        extraction["recommendations"][0]["foil"] = None
        extra = deepcopy(extraction["recommendations"][-1])
        extra["card"] = "Newly Recovered Example"
        extraction["recommendations"].append(extra)
        transcript = {"segments": [], "timing_repairs": [{"chunk": 1, "validated_audio": True}]}
        with patch.object(pipeline.transcriber, "transcribe", return_value=transcript), patch.object(
            pipeline.extractor, "extract", return_value=extraction
        ), patch("ffw.transcript_timing.align_published_quotes", return_value=deepcopy(original)):
            pipeline.process_episode(item, force=True)
        after = load_json(output / "summary.json")["recommendations"]
        self.assertEqual(len(original) + 1, len(after))
        self.assertEqual(original[0]["foil"], after[0]["foil"])
        self.assertEqual(original[0]["id"], after[0]["id"])

    def test_timing_repair_failure_preserves_published_files(self):
        pipeline, item, output = self.published()
        before = {path.name: path.read_bytes() for path in output.iterdir() if path.is_file()}
        compressed = {"segments": [{"start": i / 2, "end": i / 2 + .1, "text": "word " * 70} for i in range(50)]}
        with patch.object(pipeline.transcriber, "transcribe", side_effect=[compressed, RuntimeError("503 UNAVAILABLE")]):
            result = pipeline.process_episode(item, force=True)
        self.assertEqual("failed", result.status)
        self.assertEqual(before, {path.name: path.read_bytes() for path in output.iterdir() if path.is_file()})

    def test_successful_repair_saved_before_next_repair_fails(self):
        pipeline, item, _ = self.published()
        pipeline.settings = replace(pipeline.settings, retain_transcripts=True)
        item = replace(item, fixture={})
        compressed = {"text": "original evidence", "segments": [
            {"start": offset + i / 2, "end": offset + i / 2 + .1, "text": "word " * 70}
            for offset in (0, 900) for i in range(50)
        ]}
        healthy = {"segments": [{"start": 600, "end": 650, "text": "Recovered first chunk."}]}
        with patch.object(pipeline.audio, "prepare", return_value=[Path("first"), Path("second")]), patch.object(
            pipeline.transcriber, "transcribe", side_effect=[compressed, healthy, RuntimeError("503 UNAVAILABLE")]
        ):
            result = pipeline.process_episode(item, force=True)
        self.assertEqual("failed", result.status)
        retained = next((pipeline.settings.work_dir / "transcripts").glob("*.json.gz"))
        with gzip.open(retained, "rt", encoding="utf-8") as source:
            saved = json.load(source)["transcript"]
        self.assertEqual([1], [repair["chunk"] for repair in saved["timing_repairs"]])
        self.assertIn("Recovered first chunk.", [s["text"] for s in saved["segments"]])
        self.assertEqual("original evidence", saved["text"])

    def test_incremental_mode_saves_two_chunks_instead_of_spending_on_three(self):
        pipeline = Pipeline.mock(replace(self.settings, retain_transcripts=True))
        item = replace(candidate(), duration_seconds=2700)
        broken = {"text": "original evidence", "chunk_count": 3, "segments": [
            {"start": c * 900 + i / 2, "end": c * 900 + i / 2 + .1, "text": "word " * 70}
            for c in range(3) for i in range(50)]}
        repaired = {"segments": [{"start": 100, "end": 200, "text": "Recovered speech"}]}
        with patch.dict(os.environ, {"FFW_INCREMENTAL_REPAIR": "true"}), patch.object(
            pipeline.audio, "prepare", return_value=[Path("one"), Path("two"), Path("three")]
        ), patch.object(pipeline.downloader, "download", return_value=Path("download")), patch.object(
            pipeline.transcriber, "transcribe", side_effect=[broken, json.loads(json.dumps(repaired)), json.loads(json.dumps(repaired))]
        ) as transcribe, patch.object(pipeline.extractor, "extract") as extract:
            result = pipeline.process_episode(item, force=True)
        self.assertEqual("failed", result.status)
        self.assertEqual(3, transcribe.call_count)
        self.assertEqual(("repair_progress_saved", True, False), classify_failure(result.message))
        extract.assert_not_called()
        saved = json.load(gzip.open(next((self.settings.work_dir / "transcripts").glob("*.json.gz")), "rt"))["transcript"]
        self.assertEqual([1,2], [r["chunk"] for r in saved["timing_repairs"]])

    def test_nonzero_replacement_cannot_remove_published_card(self):
        pipeline, item, output = self.published()
        original = load_json(output / "summary.json")
        extraction = pipeline.extractor.extract(item, {})
        extraction["recommendations"][0]["card"] = "Unexpected Replacement Card"
        with patch.object(pipeline.extractor, "extract", return_value=extraction):
            result = pipeline.process_episode(item, force=True)
        self.assertEqual("needs_review", result.status)
        self.assertEqual(original["recommendations"], load_json(output / "summary.json")["recommendations"])
        self.assertTrue(list((self.settings.work_dir / "reprocess-reports").glob("*.candidate.json")))

    def test_failed_rerun_keeps_published_files_and_logs_failure(self):
        pipeline, item, output = self.published()
        before = {path.name: path.read_bytes() for path in output.iterdir() if path.is_file()}
        with patch.object(pipeline.transcriber, "transcribe", side_effect=RuntimeError("503 UNAVAILABLE")):
            result = pipeline.process_episode(item, force=True)
        self.assertEqual("failed", result.status)
        self.assertEqual(before, {path.name: path.read_bytes() for path in output.iterdir() if path.is_file()})
        state = pipeline.state.get(item.guid)
        self.assertEqual("complete", state["status"])
        self.assertGreater(state["pick_count"], 0)
        self.assertEqual("transcribing", state["last_attempt_error"]["stage"])
        records = [load_json(path) for path in (self.root / "state/attempts").glob("*.json")]
        failed = [record for record in records if record["episode"]["guid"] == item.guid and record["outcome"] == "failed"]
        self.assertTrue(failed[0]["preserved_previous"])
        self.assertEqual([], validate_archive(self.settings.archive_dir, self.settings.state_file))

    def test_mid_publish_failure_rolls_back_previous_output(self):
        pipeline, item, output = self.published()
        before = {path.name: path.read_bytes() for path in output.iterdir() if path.is_file()}
        failed = False
        def write(path, contents):
            nonlocal failed
            if path.name == "summary.md" and not failed:
                failed = True
                raise OSError("simulated write failure")
            atomic_write_text(path, contents)
        with patch("ffw.pipeline.atomic_write_text", side_effect=write):
            result = pipeline.process_episode(item, force=True)
        self.assertEqual("failed", result.status)
        self.assertEqual(before, {path.name: path.read_bytes() for path in output.iterdir() if path.is_file()})

    def test_passes_and_idempotent_skips_are_logged(self):
        pipeline, item, _ = self.published()
        before = self.settings.state_file.read_bytes()
        pipeline.process_episode(item)
        self.assertEqual(before, self.settings.state_file.read_bytes())
        records = [load_json(path) for path in (self.root / "state/attempts").glob("*.json")]
        self.assertIn("complete", [record["outcome"] for record in records])
        self.assertIn("skipped", [record["outcome"] for record in records])
        self.assertIn("**skipped**", (self.root / "state/episode-attempts.md").read_text(encoding="utf-8"))

    def test_preflight_prevents_expensive_calls_on_invalid_archive(self):
        settings = Settings(self.root, self.root / "archive", self.root / "state/episodes.json",
                            self.root / ".ffw-work", mode="live")
        settings.archive_dir.mkdir()
        (settings.archive_dir / "index.json").write_text('{"sentinel": true}', encoding="utf-8")
        pipeline = Pipeline.mock(settings)
        pipeline.feed = types.SimpleNamespace(episodes=lambda: [candidate()])
        pipeline.downloader = Mock()
        with self.assertRaisesRegex(ValueError, "preflight failed"):
            pipeline.run(force_guid=candidate().guid)
        pipeline.downloader.download.assert_not_called()

    def test_live_preflight_accepts_stored_review_and_effective_outputs(self):
        from ffw.archive import rebuild_catalog
        from ffw.reviews import persist_review
        from ffw.rendering import render_episode_markdown
        from ffw.utils import atomic_write_json
        from tests.test_reviews import summary, payload

        source = summary()
        episode_dir = self.settings.archive_dir / "episodes" / "0042-review-fixture"
        atomic_write_json(episode_dir / "summary.json", source)
        atomic_write_text(episode_dir / "summary.md", render_episode_markdown(source))
        atomic_write_json(episode_dir / "metadata.json", {
            "schema_version": "1.1.0", "synthetic": False,
            "episode": source["episode"], "processing": source["processing"],
            "outputs": {"summary_json": "episodes/0042-review-fixture/summary.json",
                        "summary_markdown": "episodes/0042-review-fixture/summary.md"},
        })
        atomic_write_json(self.settings.state_file, {"schema_version": "1.1.0", "episodes": {
            source["episode"]["guid"]: {"status": "needs_review"}
        }})
        reviews = self.root / "data" / "reviews"
        persist_review(self.settings.archive_dir, reviews, payload(source), actor="test-reviewer")
        rebuild_catalog(self.settings.archive_dir, production=True, reviews_dir=reviews)
        settings = Settings(self.root, self.settings.archive_dir, self.settings.state_file,
                            self.settings.work_dir, mode="live")
        pipeline = Pipeline.mock(settings)
        item = EpisodeCandidate(source["episode"]["guid"], 42, "Review fixture", "2026-01-01T00:00:00Z",
                                "https://audio.example/episode.mp3", "https://example.test/42", ["Host One"])
        pipeline.feed = types.SimpleNamespace(episodes=lambda: [item])
        with patch.object(pipeline.state, "discover"), patch.object(
            pipeline, "process_episode", side_effect=RuntimeError("preflight passed")
        ) as process:
            with self.assertRaisesRegex(RuntimeError, "preflight passed"):
                pipeline.run(force_guid=item.guid)
        process.assert_called_once()

    def test_journal_secrets_redacted_and_validation_failure_survives(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "super-secret", "GITHUB_RUN_ID": "123",
                                     "GITHUB_RUN_ATTEMPT": "1", "GITHUB_SHA": "abc"}):
            journal = AttemptJournal(self.settings.state_file, candidate())
            journal.record("failure", message="super-secret failed")
            journal.finish("failed", pick_count=0)
            with patch.object(sys, "argv", ["audit", "--state-dir", str(self.root / "state"), "--validation", "failure"]):
                finalize_audit()
        text = journal.path.read_text(encoding="utf-8")
        self.assertNotIn("super-secret", text)
        self.assertEqual("failure", load_json(journal.path)["workflow_validation"])
        self.assertFalse(load_json(journal.path)["publication_eligible"])
        self.assertTrue((self.root / "state/runs/123-1.json").exists())

    def test_auto_retained_transcript_avoids_transcriber_call(self):
        pipeline, item, _ = self.published()
        from ffw.utils import episode_slug
        slug = episode_slug(item.episode_number, item.title, item.guid)
        directory = self.settings.work_dir / "transcripts"
        directory.mkdir(parents=True, exist_ok=True)
        with gzip.open(directory / f"{slug}.json.gz", "wt", encoding="utf-8") as output:
            json.dump({"episode": {"guid": item.guid, "audio_url": item.audio_url},
                       "prompt_version": "older-extraction-policy", "transcription_prompt_version": TRANSCRIPTION_PROMPT_VERSION,
                       "transcript": {"segments": []}}, output)
        with patch.dict(os.environ, {"FFW_AUTO_REUSE_TRANSCRIPTS": "true"}), patch.object(pipeline.transcriber, "transcribe") as transcribe:
            result = pipeline.process_episode(item, force=True)
        self.assertEqual("complete", result.status)
        transcribe.assert_not_called()

    def test_atomic_write_retries_brief_windows_lock(self):
        locked = PermissionError("scanner lock")
        locked.winerror = 32
        with patch.object(Path, "replace", side_effect=[locked, None]) as replace, patch("ffw.utils.time.sleep") as sleep:
            atomic_write_text(self.root / "output.json", "{}")
        self.assertEqual(2, replace.call_count)
        sleep.assert_called_once_with(0.02)

    def test_atomic_write_does_not_hide_real_permission_failure(self):
        with patch.object(Path, "replace", side_effect=PermissionError("not writable")) as replace, patch("ffw.utils.time.sleep") as sleep:
            with self.assertRaises(PermissionError):
                atomic_write_text(self.root / "output.json", "{}")
        self.assertEqual(1, replace.call_count)
        sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
