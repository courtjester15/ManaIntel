import json
from pathlib import Path
import subprocess
import sys
import unittest

from tests.workspace import workspace_temp
from tools.replay_evaluation import markdown, replay


class ExtractionReplayTests(unittest.TestCase):
    def setUp(self):
        self.root = workspace_temp(self)
        self.inventory = {"notice": "Scoped evidence", "cases": []}
        self.journal = {"kind": "bounded_quality_evaluation", "phase": "extraction",
                        "run_id": "123", "results": []}
        for number in (1, 2, 3, 4):
            path = f"published-{number}.json"
            self.inventory["cases"].append({
                "id": f"case-{number}", "episode_guid": f"episode-{number}", "summary_path": path,
                "basis": "synthetic", "scope": "First pick clock", "unscored": ["Speaker"],
                "expected_picks": [{"cards": ["Card"], "start_window": [10, 20]}],
            })
            self.write(path, self.summary(number, 15))

    def write(self, path, value):
        (self.root / path).write_text(json.dumps(value), encoding="utf-8")

    def summary(self, number, start):
        return {"episode": {"guid": f"episode-{number}", "episode_number": number},
                "recommendations": [] if start is None else [{"card": "Card", "start_seconds": start}]}

    def add_result(self, number, model="model-a", outcome="response", start=15, file=True, **extra):
        self.journal["results"].append({
            "episode": number, "model": model, "policy": "candidate", "outcome": outcome,
            "pick_count": int(start is not None), **extra,
        })
        if file:
            self.write(f"extract-{number}-{model}-candidate.json", self.summary(number, start))

    def report(self, **kwargs):
        self.write("journal.json", self.journal)
        return replay(self.inventory, self.root, self.root, **kwargs)

    def test_different_coverage_uses_only_common_cases_for_paired_totals(self):
        self.add_result(1, start=None)
        self.add_result(2)
        self.add_result(1, model="model-b", start=5)
        self.add_result(3, model="model-b", outcome="stopped", file=False)
        self.add_result(4, model="model-b", file=False)
        report = self.report()
        model_a, model_b = report["variants"]
        self.assertEqual(["case-1"], report["common_cases"])
        self.assertEqual({"expected": 8, "passed": 2, "failed": 1, "blocked": 1, "unscored": 4,
                          "case_coverage": {"scored": 2, "stopped": 0, "not_run": 2, "missing_response": 0}},
                         model_a["totals"])
        self.assertEqual(0, model_a["common_case_totals"]["passed"])
        self.assertEqual(1, model_b["common_case_totals"]["passed"])
        self.assertEqual(["scored", "not_run", "stopped", "missing_response"],
                         [row["status"] for row in model_b["cases"]])
        self.assertEqual(2, len(model_a["cases"][0]["regressions"]))
        self.assertEqual(64, len(model_a["cases"][0]["response_sha256"]))
        self.assertIn("| case-3 | not run | stopped |", markdown(report))

    def test_two_cases_can_share_one_candidate(self):
        second_case = dict(self.inventory["cases"][0], id="case-1-additional")
        self.inventory["cases"].append(second_case)
        self.add_result(1)
        report = self.report(case_ids=["case-1", "case-1-additional"])
        self.assertEqual(["case-1", "case-1-additional"], report["common_cases"])
        self.assertEqual(4, report["variants"][0]["totals"]["passed"])

    def test_stale_files_and_wrong_episode_responses_cannot_be_scored(self):
        self.add_result(1, outcome="stopped")
        self.write("extract-2-model-a-candidate.json", self.summary(2, 15))
        report = self.report(case_ids=["case-1", "case-2"])
        self.assertEqual(["stopped", "not_run"], [row["status"] for row in report["variants"][0]["cases"]])
        self.add_result(2, file=False)
        self.write("extract-2-model-a-candidate.json", self.summary(1, 15))
        with self.assertRaisesRegex(ValueError, "GUID"):
            self.report()
        self.write("extract-2-model-a-candidate.json", self.summary(2, None))
        with self.assertRaisesRegex(ValueError, "pick count differs"):
            self.report()

    def test_journal_identity_disambiguates_reused_episode_numbers(self):
        self.write("published-2.json", dict(self.summary(2, 15), episode={"guid": "episode-2", "episode_number": 1}))
        self.add_result(1)
        with self.assertRaisesRegex(ValueError, "multiple inventory GUIDs"):
            self.report(case_ids=["case-1"])
        self.journal["results"][0]["episode_guid"] = "episode-1"
        report = self.report(case_ids=["case-1", "case-2"])
        self.assertEqual(["scored", "not_run"], [row["status"] for row in report["variants"][0]["cases"]])

    def test_malformed_journal_is_rejected(self):
        self.add_result(1)
        self.add_result(1)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.report()
        self.journal["results"][1]["model"] = "../outside"
        with self.assertRaisesRegex(ValueError, "invalid model"):
            self.report()

    def test_cli_exits_nonzero_for_incomplete_coverage_and_accepts_filtered_replay(self):
        self.add_result(1)
        self.write("journal.json", self.journal)
        self.write("inventory.json", self.inventory)
        script = Path(__file__).resolve().parents[1] / "tools/replay_evaluation.py"
        command = [sys.executable, str(script), str(self.root), "--archive", str(self.root),
                   "--inventory", str(self.root / "inventory.json"), "--format", "json"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertEqual(6, json.loads(result.stdout)["variants"][0]["totals"]["unscored"])
        result = subprocess.run(command + ["--case", "case-1"], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        result = subprocess.run(command + ["--variant", "unknown"], capture_output=True, text=True)
        self.assertEqual(2, result.returncode)
        self.assertIn("Unknown variant", result.stderr)
