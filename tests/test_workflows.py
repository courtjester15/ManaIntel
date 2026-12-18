from __future__ import annotations

import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from tests.workspace import workspace_temp

try:
    import yaml
except ImportError:
    yaml = None


@unittest.skipIf(yaml is None, "Install the test extra for YAML validation")
class WorkflowTests(unittest.TestCase):
    def test_staged_fidelity_guard_blocks_both_pages_upload_paths(self):
        root = Path(__file__).resolve().parents[1]
        for filename in ("ffw.yml", "review.yml"):
            workflow = yaml.load((root / ".github/workflows" / filename).read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
            steps = next(iter(workflow["jobs"].values()))["steps"]
            names = [step.get("name") for step in steps]
            guard = names.index("Verify staged publication fidelity")
            build = names.index("Build clean Pages artifact")
            self.assertLess(build, guard)
            self.assertIn("python -m ffw.pick_exports --site-dir _site", steps[build]["run"])
            self.assertLess(guard, names.index("Upload Pages artifact"))
            self.assertIn("verify-publication --site-dir _site", steps[guard]["run"])
            self.assertNotEqual("true", steps[guard].get("continue-on-error"))
            self.assertNotIn("always()", steps[guard].get("if", ""))
            if filename == "ffw.yml":
                upload = steps[names.index("Upload Pages artifact")]
                self.assertNotIn("always()", upload["if"])
                self.assertEqual("pages_upload", upload["id"])
                self.assertEqual("${{ steps.pages_upload.outcome == 'success' }}",
                                 workflow["jobs"]["publish"]["outputs"]["pages_ready"])

    def workflows(self):
        root = Path(__file__).resolve().parents[1]
        return [yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
                for path in [root / ".github/workflows/ffw.yml", root / ".github/workflows/reprocess-queue.yml"]]

    def test_manual_recovery_configuration_cannot_leak_into_offline_checks(self):
        for workflow in self.workflows():
            steps = next(iter(workflow["jobs"].values()))["steps"]
            test_step = next(step for step in steps if step.get("name") == "Run network-free tests")
            self.assertEqual("false", test_step["env"]["FFW_RECOVER_HOSTS"])
            self.assertEqual("2", test_step["env"]["FFW_TIMING_REPAIR_MAX_CHUNKS"])

    def test_workflows_parse_and_step_references_exist(self):
        for workflow in self.workflows():
            self.assertIn("on", workflow)
            for job in workflow["jobs"].values():
                ids = [step["id"] for step in job["steps"] if "id" in step]
                self.assertEqual(len(ids), len(set(ids)))
                for step in job["steps"]:
                    for referenced in re.findall(r"steps\.([a-zA-Z_0-9]+)\.", str(step)):
                        self.assertIn(referenced, ids)

    def test_inline_python_compiles_without_running_providers(self):
        for workflow in self.workflows():
            for job in workflow["jobs"].values():
                for step in job["steps"]:
                    run = step.get("run", "")
                    for code in re.findall(r"<<'PY'\n(.*?)\nPY(?:\n|$)", run, re.S):
                        compile(code, step.get("name", "workflow"), "exec")

    def test_shared_cache_identity_and_failure_evidence(self):
        for workflow in self.workflows():
            steps = next(iter(workflow["jobs"].values()))["steps"]
            restores = [step for step in steps if step.get("uses") == "actions/cache/restore@v4"]
            self.assertTrue(any(step["with"]["path"] == ".ffw-work/chunk-checkpoints" for step in restores))
            self.assertTrue(any(step["with"]["path"] == ".ffw-work/transcripts" for step in restores))
            self.assertTrue(any(step.get("id") == "preflight" for step in steps))
            audit = next(step for step in steps if step.get("id") == "audit")
            self.assertIn("always()", audit["if"])
            persistence = next(step for step in steps if "git add state/episode-attempts.md" in step.get("run", ""))
            self.assertIn("always()", persistence["if"])
            self.assertIn("steps.validation.outcome", str(persistence))

    def test_media_installation_follows_preflight_and_cleanup_gate(self):
        for workflow in self.workflows():
            steps = next(iter(workflow["jobs"].values()))["steps"]
            media = next(i for i, step in enumerate(steps) if "apt-get install --yes ffmpeg" in step.get("run", ""))
            preflight = next(i for i, step in enumerate(steps) if step.get("id") == "preflight")
            self.assertLess(preflight, media)
            if workflow["name"] == "ManaIntel nightly cleanup":
                self.assertEqual(steps[preflight]["if"], steps[media]["if"])
            else:
                self.assertIn("inputs.mode != 'deploy_only'", steps[media]["if"])

    @unittest.skipUnless(shutil.which("git"), "git required")
    def test_pages_gate_uses_persisted_public_archive_changes(self):
        git_executable = Path(shutil.which("git"))
        bash = (git_executable.parent.parent / "bin" / "bash.exe"
                if os.name == "nt" else shutil.which("bash"))
        if not bash or not Path(bash).is_file():
            self.skipTest("Bash required to execute the workflow scripts")

        repo = workspace_temp(self)
        origin = repo / "origin.git"
        checkout = repo / "checkout"
        git = str(git_executable)
        subprocess.run([git, "init", "--bare", "--initial-branch=master", str(origin)],
                       check=True, capture_output=True)
        subprocess.run([git, "clone", str(origin), str(checkout)], check=True, capture_output=True)

        def run(*command, env=None):
            result = subprocess.run(command, cwd=checkout, env=env, capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            return result.stdout.strip()

        def bash_outputs(script, **variables):
            output = checkout / "outputs"
            output.unlink(missing_ok=True)
            env = {**os.environ, **variables, "GITHUB_OUTPUT": "outputs",
                   "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")}
            run(str(bash), "--noprofile", "--norc", "-eo", "pipefail", "-c", script, env=env)
            return dict(line.split("=", 1) for line in output.read_text().splitlines())

        journal = checkout / "state" / "runs" / "run.json"
        journal.parent.mkdir(parents=True)
        journal.write_text("{}")
        (checkout / "state" / "episode-attempts.md").write_text("baseline")
        archive = checkout / "archive" / "index.json"
        archive.parent.mkdir()
        archive.write_text('{"status":"baseline"}')
        run(git, "add", ".")
        run(git, "-c", "user.name=Test", "-c", "user.email=test@example.test", "commit", "-m", "baseline")
        run(git, "push", "origin", "master")

        steps = {step["id"]: step for step in self.workflows()[0]["jobs"]["publish"]["steps"] if "id" in step}
        persist = steps["persist"]["run"]
        gate = steps["pages_gate"]["run"]

        # Journal-only updates are retained remotely, including capacity
        # deferrals. A validated episode failure still publishes its status.
        for validation, label, change_archive, expected in (
                ("success", "no-op", False, "false"),
                ("success", "episode-failed", True, "true"),
                ("failure", "invalid-archive", True, "false")):
            with self.subTest(label=label):
                journal.write_text('{"run":"' + label + '"}')
                if change_archive:
                    archive.write_text('{"status":"' + label + '"}')
                outputs = bash_outputs(persist, VALIDATION=validation, PRODUCTION_BRANCH="master")
                self.assertEqual({"changed": "true", "archive_changed": expected}, outputs)
                self.assertIn(label, run(git, "show", "origin/master:state/runs/run.json"))
                if validation == "failure":
                    self.assertIn("episode-failed", run(git, "show", "origin/master:archive/index.json"))
                self.assertEqual({"ready": expected}, bash_outputs(
                    gate, EVENT_NAME="schedule", REQUEST_MODE="", REQUEST_DEPLOY="false", ARCHIVE_CHANGED=expected))

        for event, mode, deploy, changed, ready in (
                ("push", "", "false", "false", "true"),
                ("workflow_dispatch", "deploy_only", "false", "false", "true"),
                ("workflow_dispatch", "next", "false", "true", "false"),
                ("workflow_dispatch", "next", "true", "true", "true"),
                ("workflow_dispatch", "next", "true", "false", "false")):
            with self.subTest(event=event, mode=mode, deploy=deploy, changed=changed):
                self.assertEqual({"ready": ready}, bash_outputs(
                    gate, EVENT_NAME=event, REQUEST_MODE=mode, REQUEST_DEPLOY=deploy, ARCHIVE_CHANGED=changed))


if __name__ == "__main__":
    unittest.main()
