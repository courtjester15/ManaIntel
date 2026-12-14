import json
import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from ffw.capacity import CapacityStopped, record_failure, reserve
from ffw.config import Settings
from ffw.production import GeminiExtractor, GeminiTranscriber, production_adapters
from ffw.utils import load_json
from tests.test_reliability import candidate
from tests.workspace import workspace_temp


class ModelFallbackCapacityTests(unittest.TestCase):
    def setUp(self):
        self.root = workspace_temp(self)
        self.sdk = SimpleNamespace(GenerateContentConfig=lambda **kwargs: kwargs,
                                   Part=SimpleNamespace(from_bytes=lambda **kwargs: kwargs))
        self.payload = {"text": "Some source speech.", "recommendations": [], "segments": [
            {"start": "00:00.000", "end": "00:10.000", "text": "Some source speech."}]}

    def environment(self, kind, **extra):
        return patch.dict(os.environ, {"FFW_CAPACITY_PATH": str(self.root / (kind + ".json")),
            "FFW_OPTIONAL_WORK": "true", "FFW_REQUEST_DAILY_BUDGET": "48",
            "FFW_PRIMARY_REQUEST_RESERVE": "16", "FFW_OPTIONAL_RUN_REQUEST_BUDGET": "16",
            "GITHUB_RUN_ID": "current", **extra})

    def adapter(self, kind):
        if kind == "extraction":
            adapter = GeminiExtractor("primary", fallback_model_name="fallback", retry_delay_seconds=0)
            return adapter, lambda client: adapter._generate(client, self.sdk, [])
        adapter = GeminiTranscriber("primary", 900, fallback_model_name="fallback",
            retry_delay_seconds=0, checkpoint_root=self.root / (kind + "-checkpoints"))
        if kind == "transcription":
            return adapter, lambda client: adapter._transcribe_chunk(client, self.sdk, [])
        adapter._rescue_calls_remaining = 2
        audio = self.root / "clip.mp3"
        audio.write_bytes(b"source")
        return adapter, lambda client: adapter._repair_clip(
            client, self.sdk, candidate(), audio, 10, "exact-source-fingerprint", 0, Mock())

    def client(self, error):
        def generate(**kwargs):
            if kwargs["model"] == "primary":
                raise error
            return SimpleNamespace(text=json.dumps(self.payload), usage_metadata=None)
        return SimpleNamespace(models=SimpleNamespace(generate_content=Mock(side_effect=generate)))

    def test_configured_repair_fallback_routes_only_adaptive_clips_and_keeps_checkpoints(self):
        episode = candidate()
        audio = self.root / "clip.mp3"
        audio.write_bytes(b"source")
        with self.environment("repair-routing", FFW_TRANSCRIPTION_MODEL="primary",
                              FFW_TRANSCRIPTION_FALLBACK_MODEL="primary",
                              FFW_EXTRACTION_MODEL="primary", FFW_EXTRACTION_FALLBACK_MODEL="primary",
                              FFW_REPAIR_FALLBACK_MODEL="repair-fallback", FFW_AI_PROVIDER="gemini"):
            settings = Settings.load(self.root)
            _, _, _, adapter, extractor = production_adapters(settings)
            original = GeminiTranscriber("primary", settings.audio_chunk_seconds)
            self.assertIsNone(adapter.fallback_model_name)
            self.assertIsNone(extractor.fallback_model_name)
            fingerprint = adapter._checkpoint_fingerprint(episode, [audio], "prompt")
            self.assertEqual(original._checkpoint_fingerprint(episode, [audio], "prompt"), fingerprint)
            client = self.client(RuntimeError("503 UNAVAILABLE"))
            args = (client, self.sdk, episode, audio, 10, fingerprint, 0, Mock())
            self.assertEqual("repair-fallback", adapter._repair_clip(*args)[1])
            self.assertEqual("repair-fallback", adapter._repair_clip(*args)[1])
            self.assertEqual(["primary", "repair-fallback"],
                             [call.kwargs["model"] for call in client.models.generate_content.call_args_list])

    def test_503_uses_distinct_fallback_once_and_keeps_cooldown_and_checkpoint(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind), patch("ffw.production.time.sleep") as sleep:
                adapter, invoke = self.adapter(kind)
                client = self.client(RuntimeError("503 UNAVAILABLE"))
                _, model = invoke(client)
                self.assertEqual("fallback", model)
                self.assertEqual(["primary", "fallback"], [c.kwargs["model"] for c in client.models.generate_content.call_args_list])
                sleep.assert_not_called()
                day = next(iter(load_json(self.root / (kind + ".json"))["days"].values()))
                self.assertEqual(1, day["primary"]["requests"])
                self.assertIn("blocked_until", day["primary"])
                self.assertEqual(1, day["fallback"]["requests"])
                if kind == "repair":
                    self.assertEqual(0, adapter._rescue_calls_remaining)
                    invoke(client)
                    self.assertEqual(2, client.models.generate_content.call_count)

    def test_preexisting_primary_cooldown_skips_primary_without_a_call(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind):
                with patch.dict(os.environ, {"GITHUB_RUN_ID": "earlier"}):
                    record_failure(reserve("primary"), RuntimeError("503 UNAVAILABLE"))
                _, invoke = self.adapter(kind)
                client = self.client(RuntimeError("primary should never be requested"))
                self.assertEqual("fallback", invoke(client)[1])
                self.assertEqual(["fallback"], [c.kwargs["model"] for c in client.models.generate_content.call_args_list])

    def test_shared_run_limit_blocks_fallback_after_failed_call(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind, FFW_OPTIONAL_RUN_REQUEST_BUDGET="1"):
                _, invoke = self.adapter(kind)
                client = self.client(RuntimeError("503 UNAVAILABLE"))
                with self.assertRaisesRegex(CapacityStopped, "optional run"):
                    invoke(client)
                self.assertEqual(1, client.models.generate_content.call_count)

    def test_explicit_daily_exhaustion_does_not_switch_models(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind):
                _, invoke = self.adapter(kind)
                client = self.client(RuntimeError("429 requestsPerDay quota exceeded"))
                with self.assertRaisesRegex(RuntimeError, "requestsPerDay"):
                    invoke(client)
                self.assertEqual(1, client.models.generate_content.call_count)

    def test_explicit_daily_exhaustion_stops_even_without_a_local_ledger(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind, FFW_CAPACITY_PATH=""):
                _, invoke = self.adapter(kind)
                client = self.client(RuntimeError("429 requestsPerDay quota exceeded"))
                with self.assertRaisesRegex(RuntimeError, "requestsPerDay"):
                    invoke(client)
                self.assertEqual(1, client.models.generate_content.call_count)

    def test_unavailable_fallback_preserves_original_503_without_retry(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind):
                record_failure(reserve("fallback"), RuntimeError("503 UNAVAILABLE"))
                _, invoke = self.adapter(kind)
                client = self.client(RuntimeError("503 UNAVAILABLE: original primary outage"))
                with self.assertRaisesRegex(RuntimeError, "original primary outage"):
                    invoke(client)
                self.assertEqual(1, client.models.generate_content.call_count)

    def test_fallback_daily_exhaustion_is_a_stop_not_another_request(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind):
                record_failure(reserve("fallback"), RuntimeError("429 requestsPerDay quota exceeded"))
                _, invoke = self.adapter(kind)
                client = self.client(RuntimeError("503 UNAVAILABLE"))
                with self.assertRaises(CapacityStopped):
                    invoke(client)
                self.assertEqual(1, client.models.generate_content.call_count)

    def test_all_models_blocked_makes_no_provider_requests(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind):
                for model in ("primary", "fallback"):
                    record_failure(reserve(model), RuntimeError("503 UNAVAILABLE"))
                _, invoke = self.adapter(kind)
                client = self.client(RuntimeError("no request allowed"))
                with self.assertRaisesRegex(CapacityStopped, "unavailable"):
                    invoke(client)
                client.models.generate_content.assert_not_called()

    def test_permanent_error_is_not_hidden_by_fallback(self):
        for kind in ("transcription", "extraction", "repair"):
            with self.subTest(kind=kind), self.environment(kind):
                _, invoke = self.adapter(kind)
                client = self.client(RuntimeError("401 API key invalid"))
                with self.assertRaisesRegex(RuntimeError, "401"):
                    invoke(client)
                self.assertEqual(1, client.models.generate_content.call_count)

    def test_repair_rescue_cap_counts_the_failed_primary_request(self):
        with self.environment("repair"):
            adapter, invoke = self.adapter("repair")
            adapter._rescue_calls_remaining = 1
            client = self.client(RuntimeError("503 UNAVAILABLE"))
            with self.assertRaisesRegex(RuntimeError, "split recovery call budget exhausted"):
                invoke(client)
            self.assertEqual(1, client.models.generate_content.call_count)
