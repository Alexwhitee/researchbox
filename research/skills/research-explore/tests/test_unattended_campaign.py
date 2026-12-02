"""Exercise the optional controller against actual short, local processes."""

import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import time
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/campaign_runner.py"
EVAL = """
import argparse, json, sys, time
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument("--data")
p.add_argument("--output")
p.add_argument("--wait", type=float)
p.add_argument("--width", type=int)
p.add_argument("--scale", type=int)
a = p.parse_args()
data = json.loads(Path(a.data).read_text())
time.sleep(a.wait)
data["score"] += a.width + a.scale
Path(a.output).write_text(json.dumps(data))
sys.exit(9 if a.width == 2 else 0)
"""


@unittest.skipUnless(os.name == "posix", "campaign controllers use POSIX locks")
class CampaignTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.repo, self.output, self.config = root / "workspace", root / "run", root / "config.json"
        self.repo.mkdir()
        self.git("init", "-q")
        (self.repo / "eval.py").write_text(EVAL, encoding="utf-8")
        self.git("add", "eval.py")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "test evaluator")
        self.data, self.baseline = root / "validation.json", root / "baseline.json"
        self.data.write_text('{"split":"validation","dataset":"sample","score":4}', encoding="utf-8")
        self.baseline.write_text('{"split":"validation","dataset":"sample","score":5}', encoding="utf-8")
        self.campaign = {
            "current_research": self.git("rev-parse", "HEAD"),
            "dataset": "sample",
            "evaluation_source": {"path": "eval.py", "validation_path": str(self.data), "split": "validation",
                                  "primary_metric": "score", "metric_goal": "maximize"},
            "compute_budget": {"max_runtime_hours": 0.03},
            "variant_spec": {"base_command": shlex.join([sys.executable, "eval.py", "--data", "{validation}",
                                                        "--output", "{metrics}", "--wait", "0"]),
                             "variant_axes": {"width": ["1", "2", "3"], "scale": ["0", "1"]}},
            "unattended": {"backend": "local", "baseline_results": str(self.baseline),
                           "baseline_values": {"width": "1", "scale": "0"},
                           "probe_timeout_seconds": 10, "max_probes": 3},
        }

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True).strip()

    def cli(self, mode, *extra):
        args = [sys.executable, str(SCRIPT), mode, "--output-dir", str(self.output)]
        if mode in ("plan", "run"):
            args += ["--campaign", str(self.config), "--repo", str(self.repo)]
        return [*args, *extra]

    def run_cli(self, mode, *extra):
        return subprocess.run(self.cli(mode, *extra), capture_output=True, text=True, timeout=35)

    def fingerprint(self):
        self.config.write_text(json.dumps(self.campaign), encoding="utf-8")
        result = self.run_cli("plan")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["fingerprint"]

    def state(self):
        return json.loads((self.output / "state.json").read_text())

    def wait_for_active_probe(self, process):
        deadline = time.monotonic() + 12
        while time.monotonic() < deadline and process.poll() is None:
            for state in self.output.glob("probes/*/runtime/*/state.json"):
                if json.loads(state.read_text()).get("status") == "running":
                    return
            time.sleep(0.05)
        self.fail("probe did not start")

    def test_auto_search_budget_and_failed_file(self):
        token = self.fingerprint()
        self.assertFalse(self.output.exists())
        bad = self.run_cli("run", "--approve", "unapproved")
        self.assertEqual(bad.returncode, 2, bad.stderr)
        run = self.run_cli("run", "--approve", token)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        state = self.state()
        self.assertEqual(state["reason"], "budget exhausted")
        self.assertEqual([(p["status"], p["values"]) for p in state["probes"]],
                         [("failed", {"width": "2", "scale": "0"}), ("succeeded", {"width": "3", "scale": "0"}),
                          ("succeeded", {"width": "3", "scale": "1"})])
        self.assertEqual(state["best"]["score"], 8)
        self.assertIn("PRELIMINARY_NON_PAPER", (self.output / "brief.md").read_text())
        self.assertNotEqual(self.run_cli("resume").returncode, 0)

    def test_input_changes_invalidate_approval(self):
        token = self.fingerprint()
        self.data.write_text('{"split":"validation","dataset":"sample","score":9}', encoding="utf-8")
        run = self.run_cli("run", "--approve", token)
        self.assertEqual(run.returncode, 2)
        self.assertIn("fingerprint differs", run.stderr)
        self.assertFalse(self.output.exists())

    def test_controller_disconnect_and_stop(self):
        self.campaign["variant_spec"]["base_command"] = self.campaign["variant_spec"]["base_command"][:-1] + "8"
        self.campaign["unattended"].update(max_probes=1, probe_timeout_seconds=20)
        token = self.fingerprint()
        process = subprocess.Popen(self.cli("run", "--approve", token))
        self.addCleanup(process.wait, 25)
        self.addCleanup(lambda: process.kill() if process.poll() is None else None)
        self.wait_for_active_probe(process)
        original = self.state()["probes"][0]["id"]
        duplicate = self.run_cli("resume")
        self.assertEqual(duplicate.returncode, 2, duplicate.stderr)
        process.kill()
        process.wait(timeout=5)
        self.assertEqual(self.run_cli("stop").returncode, 0)
        state = self.state()
        self.assertEqual(state["status"], "stopped")
        self.assertEqual([p["id"] for p in state["probes"]], [original])
        self.assertEqual(state["probes"][0]["status"], "failed")
        self.assertTrue((self.output / "brief.md").is_file())

    def test_resume_keeps_the_existing_process(self):
        self.campaign["variant_spec"]["base_command"] = self.campaign["variant_spec"]["base_command"][:-1] + "2"
        self.campaign["unattended"]["max_probes"] = 1
        process = subprocess.Popen(self.cli("run", "--approve", self.fingerprint()))
        self.addCleanup(process.wait, 25)
        self.addCleanup(lambda: process.kill() if process.poll() is None else None)
        self.wait_for_active_probe(process)
        original = self.state()["probes"][0]["id"]
        process.kill()
        process.wait(timeout=5)
        resumed = self.run_cli("resume")
        self.assertEqual(resumed.returncode, 0, resumed.stderr)
        self.assertEqual(self.state()["status"], "completed")
        self.assertEqual([p["id"] for p in self.state()["probes"]], [original])

    def test_probe_timeout_writes_failure(self):
        self.campaign["variant_spec"]["base_command"] = self.campaign["variant_spec"]["base_command"][:-1] + "7"
        self.campaign["unattended"].update(max_probes=1, probe_timeout_seconds=1)
        result = self.run_cli("run", "--approve", self.fingerprint())
        self.assertEqual(result.returncode, 0, result.stderr)
        probe = self.state()["probes"][0]
        path, = self.output.glob("probes/*/runs/*/*/run_manifest.json")
        self.assertTrue(json.loads(path.read_text())["timed_out"])
        self.assertEqual(probe["status"], "failed")

    def test_input_changes_during_run_pause_before_next_launch(self):
        self.campaign["variant_spec"]["base_command"] = self.campaign["variant_spec"]["base_command"][:-1] + "1"
        process = subprocess.Popen(self.cli("run", "--approve", self.fingerprint()))
        self.addCleanup(process.wait, 25)
        self.addCleanup(lambda: process.kill() if process.poll() is None else None)
        self.wait_for_active_probe(process)
        self.data.write_text('{"split":"validation","dataset":"sample","score":9}', encoding="utf-8")
        self.assertEqual(process.wait(timeout=15), 1)
        state = self.state()
        self.assertEqual(state["status"], "paused")
        self.assertEqual([p["status"] for p in state["probes"]], ["blocked"])
        self.assertEqual(self.run_cli("resume").returncode, 2)


if __name__ == "__main__":
    unittest.main()
