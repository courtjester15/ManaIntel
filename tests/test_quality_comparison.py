import unittest
from contextlib import redirect_stderr
import io
from types import SimpleNamespace
from unittest.mock import patch, Mock
from ffw.capacity import CapacityStopped
from tests.workspace import workspace_temp
from tools.quality_comparison import BB, FF, main, repair_anchor_scores, request_cap


class QualityBudgetTests(unittest.TestCase):
    def test_schema_and_split_calls_share_one_cap_and_restore_normal_guard(self):
        from ffw import capacity
        normal = Mock(return_value="ticket")
        with patch.object(capacity, "reserve", normal):
            with request_cap(2):
                capacity.reserve("lite")
                capacity.reserve("flash")
                capacity.reserve("lite", check_only=True)
                with self.assertRaisesRegex(CapacityStopped, "aggregate"):
                    capacity.reserve("lite")
            self.assertIs(normal, capacity.reserve)
            self.assertEqual(3, normal.call_count)

    def test_original_daily_capacity_refusal_does_not_consume_a_request(self):
        from ffw import capacity
        with patch.object(capacity, "reserve", side_effect=[CapacityStopped("daily"), "ticket"]):
            with request_cap(1):
                with self.assertRaisesRegex(CapacityStopped, "daily"):
                    capacity.reserve("lite")
                self.assertEqual("ticket", capacity.reserve("lite"))


class RepairAnchorTests(unittest.TestCase):
    def test_names_split_across_segments_and_late_mentions_score_separately(self):
        segments = [
            {"start": 30, "end": 32, "text": "Esper"},
            {"start": 32, "end": 34, "text": "Sentinel, another pick"},
            {"start": 90, "end": 92, "text": "Odds and Ends"},
        ]
        self.assertEqual([
            {"anchor": "Esper Sentinel", "present": True, "near_source_window": True},
            {"anchor": "Odds and Ends", "present": True, "near_source_window": False},
            {"anchor": "Divining Top", "present": False, "near_source_window": False},
        ], repair_anchor_scores(segments, [("Esper Sentinel", 30, 37), ("Odds and Ends", 20, 30),
                                            ("Divining Top", 30, 37)]))


class IndependentClipTests(unittest.TestCase):
    def test_cli_selects_only_the_exact_source_episode_and_window(self):
        output = workspace_temp(self)
        episode = {"source_id": BB, "episode_number": 678}
        other_source = {"source_id": FF, "episode_number": 678}
        model = Mock()
        whisper = SimpleNamespace(WhisperModel=Mock(return_value=model))
        with (patch.dict("sys.modules", {"faster_whisper": whisper}),
              patch("tools.quality_comparison.load_json", return_value={"episodes": [other_source, episode]}),
              patch("tools.quality_comparison.source_clip") as transcribe,
              patch("tools.quality_comparison.run") as provider_comparison):
            main(["--phase", "independent", "--clip", BB, "678", "2700", "340", "--output", str(output)])
        transcribe.assert_called_once_with(model, "small.en", episode, output, 2700, 340)
        provider_comparison.assert_not_called()

    def test_local_snapshot_preflight_and_offline_model_loading(self):
        root = workspace_temp(self)
        model_dir = root / "snapshot"
        model_dir.mkdir()
        output = root / "reports"
        episode = {"source_id": BB, "episode_number": 678}
        whisper = SimpleNamespace(WhisperModel=Mock())
        argv = ["--phase", "independent", "--clip", BB, "678", "2700", "340",
                "--output", str(output), "--independent-model-dir", str(model_dir)]
        with (patch.dict("sys.modules", {"faster_whisper": whisper}),
              patch("tools.quality_comparison.load_json", return_value={"episodes": [episode]}),
              patch("tools.quality_comparison.source_clip") as transcribe):
            with redirect_stderr(io.StringIO()) as stderr, self.assertRaises(SystemExit):
                main(argv)
            self.assertIn("missing config.json, model.bin, tokenizer.json, vocabulary.txt", stderr.getvalue())
            whisper.WhisperModel.assert_not_called()
            transcribe.assert_not_called()
            self.assertFalse(output.exists())

            for name in ("config.json", "model.bin", "tokenizer.json", "vocabulary.txt"):
                (model_dir / name).touch()
            main(argv)
            whisper.WhisperModel.assert_called_once_with(
                str(model_dir.resolve()), device="cpu", compute_type="int8",
                download_root=".ffw-work/asr-models", local_files_only=True)
            transcribe.assert_called_once_with(
                whisper.WhisperModel.return_value, "small.en/local/snapshot", episode, output, 2700, 340)

    def test_cli_rejects_the_wrong_phase_invalid_clocks_and_missing_episode(self):
        for argv, message in (
                (["--phase", "source", "--clip", BB, "678", "2700", "340"], "requires --phase independent"),
                (["--phase", "independent", "--clip", BB, "678", "-1", "340"], "nonnegative start"),
                (["--phase", "independent", "--clip", BB, "678", "2700", "0"], "positive episode and duration"),
                (["--phase", "independent", "--clip", BB, "678", "2700", "340"], "found 0")):
            with (self.subTest(argv=argv), redirect_stderr(io.StringIO()) as stderr,
                  patch("tools.quality_comparison.load_json", return_value={"episodes": []}),
                  self.assertRaises(SystemExit) as error):
                main(argv)
            self.assertEqual(2, error.exception.code)
            self.assertIn(message, stderr.getvalue())
