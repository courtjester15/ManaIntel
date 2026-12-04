from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from tools.evaluate_picks import compare, compare_change, DEFAULT_INVENTORY
from tests.workspace import workspace_temp


class ExpectedPickEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.inventory = json.loads(DEFAULT_INVENTORY.read_text(encoding="utf-8"))
        self.case = self.inventory["cases"][1]
        self.summary = {"episode": {"guid": self.case["episode_guid"]}, "recommendations": [
            {"card": "Psychic Frog", "recommendation": "buy", "start_seconds": 3576},
            {"card": "Fire Crystal", "recommendation": "buy", "printing": "Final Fantasy full art",
             "entry_target": {"minimum": None, "maximum": None}, "start_seconds": 3683},
            {"card": "Suture Priest", "recommendation": "buy", "printing": "New Phyrexia",
             "start_seconds": 3786},
        ]}

    def test_missing_pick_cannot_be_hidden_by_matching_count_or_valid_structure(self):
        self.summary["recommendations"][0]["card"] = "Unrelated discussion card"
        result = compare(self.case, self.summary)
        self.assertEqual([{"card": "Psychic Frog", "field": "presence", "problem": "missing"}], result["findings"])

    def test_disappearing_pick_does_not_resolve_its_bad_fields(self):
        baseline = deepcopy(self.summary)
        baseline["recommendations"][1]["printing"] = "Final Fantasy"
        candidate = deepcopy(baseline)
        candidate["recommendations"].pop(1)
        original = deepcopy(candidate)
        result = compare_change(self.case, baseline, candidate)
        self.assertEqual(12, result["candidate"]["expected_assertions"])
        self.assertLess(result["candidate"]["checked_assertions"], 12)
        self.assertFalse(result["resolved"])
        self.assertTrue(any(item["field"] == "printing" and item["after"] == "blocked"
                            for item in result["still_unresolved"]))
        self.assertTrue(any(item["field"] == "presence" for item in result["regressions"]))
        self.assertEqual(original, candidate)

    def test_tradeoff_reports_fixed_printing_and_new_bad_clock_separately(self):
        baseline = deepcopy(self.summary)
        baseline["recommendations"][1]["printing"] = "Final Fantasy"
        candidate = deepcopy(self.summary)
        candidate["recommendations"][0]["start_seconds"] = 0
        result = compare_change(self.case, baseline, candidate)
        self.assertEqual(["printing"], [item["field"] for item in result["resolved"]])
        self.assertEqual(["start_seconds"], [item["field"] for item in result["regressions"]])
        self.assertFalse(result["still_unresolved"])

    def test_cli_baseline_comparison_keeps_nonzero_exit_for_remaining_findings(self):
        root = workspace_temp(self)
        baseline = root / "before.json"
        candidate = root / "after.json"
        baseline.write_text(json.dumps(self.summary), encoding="utf-8")
        self.summary["recommendations"][1]["printing"] = "Final Fantasy"
        candidate.write_text(json.dumps(self.summary), encoding="utf-8")
        command = [sys.executable, str(Path("tools/evaluate_picks.py").resolve()),
                   "--case", self.case["id"], "--baseline", str(baseline), "--candidate", str(candidate)]
        run = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(1, run.returncode, run.stderr)
        report = json.loads(run.stdout)["results"][0]
        self.assertEqual(1, len(report["regressions"]))
        self.assertIn("unscored", report["candidate"])
        baseline.write_text(candidate.read_text(encoding="utf-8"), encoding="utf-8")
        unchanged = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(1, unchanged.returncode, unchanged.stderr)
        report = json.loads(unchanged.stdout)["results"][0]
        self.assertFalse(report["regressions"])
        self.assertEqual(1, len(report["still_unresolved"]))
        baseline.write_text(json.dumps({"episode": {"guid": "wrong"}}), encoding="utf-8")
        invalid = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(2, invalid.returncode)
        self.assertIn("GUID", invalid.stderr)

    def test_historical_price_as_target_and_lost_variant_are_separate_findings(self):
        self.summary["recommendations"][1].update(
            printing="Final Fantasy", entry_target={"minimum": 2.5, "maximum": 5})
        result = compare(self.case, self.summary)
        self.assertEqual({"entry_target", "printing"}, {item["field"] for item in result["findings"]})

    def test_unknown_attribution_is_unscored_and_comparison_is_read_only(self):
        original = deepcopy(self.summary)
        result = compare(self.case, self.summary)
        self.assertFalse(result["findings"])
        self.assertTrue(result["unscored"])
        self.assertEqual(original, self.summary)
        self.assertNotIn("accuracy", result)

    def test_bad_clock_is_detected_without_claiming_audio_alignment(self):
        for clock in (True, "3786", None, 180):
            with self.subTest(clock=clock):
                self.summary["recommendations"][2]["start_seconds"] = clock
                self.assertEqual("start_seconds", compare(self.case, self.summary)["findings"][0]["field"])

    def test_duplicate_variants_abstain_instead_of_selecting_convenient_match(self):
        self.summary["recommendations"].append(deepcopy(self.summary["recommendations"][0]))
        self.assertEqual("ambiguous multiplicity", compare(self.case, self.summary)["findings"][0]["problem"])

    def test_wrong_episode_is_rejected_even_with_matching_cards(self):
        self.summary["episode"]["guid"] = "different-episode"
        with self.assertRaisesRegex(ValueError, "GUID"):
            compare(self.case, self.summary)

    def test_malformed_candidate_is_rejected_instead_of_looking_like_empty_success(self):
        for value in (None, [], {"episode": None},
                      {"episode": self.summary["episode"], "recommendations": ["card"]}):
            with self.subTest(candidate=value), self.assertRaises(ValueError):
                compare(self.case, value)

    def test_inventory_has_both_shows_with_evidence_and_explicit_limits(self):
        self.assertGreaterEqual(len(self.inventory["cases"]), 4)
        for case in self.inventory["cases"]:
            self.assertEqual(64, len(case["evidence"]["sha256"]))
            self.assertTrue(case["unscored"])
            if case["basis"] == "retained_transcript_plus_independent_local_asr_not_human_verified":
                check = case["evidence"]["audio_check"]
                self.assertEqual([3680, 3750], check["window_seconds"])
                self.assertEqual(64, len(check["source_sha256"]))
                self.assertEqual(64, len(check["asr_sha256"]))
                self.assertIn("separate from prior Gemini", check["method"])
            elif case["basis"] == "independent_machine_asr_and_separate_short_clip_transcription_not_human_certification":
                self.assertTrue(case["evidence"]["source_run_id"])
            elif case["basis"] == "independent_machine_asr_from_source_audio_not_human_verified":
                self.assertEqual(64, len(case["evidence"]["pcm_sha256"]))
                self.assertGreater(case["evidence"]["decoded_duration_seconds"], 0)
            elif case["basis"] == "retained_transcript_and_independent_machine_audio_checks_not_human_verified":
                self.assertEqual(64, len(case["evidence"]["price_hold_audio_check"]["pcm_sha256"]))
            else:
                self.assertIn("not_independent_audio", case["basis"])
            for pick in case["expected_picks"]:
                self.assertTrue(pick["rationale"])
                if "start_window" in pick:
                    self.assertLess(pick["start_window"][0], pick["start_window"][1])

    def test_ff538_detects_missing_hold_and_historical_price_substitution(self):
        case = next(case for case in self.inventory["cases"] if case["id"] == "ff538-prices-and-hold")
        summary = {"episode": {"guid": case["episode_guid"]}, "recommendations": [
            {**dict(card=pick["cards"][0], printing=" ".join(pick["printing_contains"]),
                    start_seconds=pick["start_window"][0]), **deepcopy(pick["equals"])}
            for pick in case["expected_picks"]
        ]}
        self.assertFalse(compare(case, summary)["findings"])
        summary["recommendations"][0]["hold"] = None
        summary["recommendations"][0]["entry_target"]["minimum"] = 150
        self.assertEqual({"hold", "entry_target"}, {f["field"] for f in compare(case, summary)["findings"]})
        summary["recommendations"][0]["card"] = "Chroma's Will"
        self.assertEqual({"card", "hold", "entry_target"}, {f["field"] for f in compare(case, summary)["findings"]})
        self.assertEqual([[1495, 1590]], case["evidence"]["price_hold_audio_check"]["windows_seconds"])


if __name__ == "__main__":
    unittest.main()
