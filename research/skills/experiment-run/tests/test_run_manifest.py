"""Tests for run_manifest.py. Run:  python -I tests/test_run_manifest.py   (from the skill directory)

Covers: manifest fields, refusal of unapproved cards, PARTIAL vs COMPLETE, exit codes and timeouts recorded
(not hidden), tamper detection with --check-files. Does not cover a real GPU or a remote host.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "run_manifest.py"
sys.path.insert(0, str(SKILL / "scripts"))
import run_manifest as rm  # noqa: E402


def cli(*args, cwd=None):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", cwd=cwd)


class Base(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.d = Path(self._t.name)
        (self.d / "src").mkdir()
        (self.d / "src" / "train.py").write_text("print('train')\n", encoding="utf-8")
        (self.d / "configs").mkdir()
        (self.d / "configs" / "c.yaml").write_text("lr: 0.1\n", encoding="utf-8")
        self.card = self.d / "E0001.json"
        self.write_card()

    def write_card(self, **over):
        card = {"experiment_id": "E0001", "card_revision": 1, "approved": True, "datasets": ["d1"],
                "seed_protocol": {"seeds": [1]}, "paper_evidence_eligible": True}
        card.update(over)
        self.card.write_text(json.dumps(card), encoding="utf-8")

    def run_exp(self, *command, extra=(), card_over=None):
        if card_over is not None:
            self.write_card(**card_over)
        return cli("run", "--card", self.card, "--run-root", self.d / "runs", "--code-dir", self.d / "src",
                   "--config-dir", self.d / "configs", *extra, "--", *command, cwd=self.d)

    def manifest(self, r):
        path = Path(r.stdout.splitlines()[0])
        return path, json.loads(path.read_text(encoding="utf-8"))


class RunTests(Base):
    def test_preexisting_metric_is_not_a_new_result(self):
        result = self.run_exp(sys.executable, "-c", "print('ready')", extra=("--metric-file", self._metric()))
        _, manifest = self.manifest(result)
        self.assertNotIn("metrics", [a["kind"] for a in manifest["artifacts"]])
        self.assertTrue(any("stale" in reason for reason in manifest["missing_declarations"]))

    def test_conflicting_approval_fails_before_launch(self):
        for change in (dict(status="draft"), dict(card_status="failed"),
                       dict(approved=False, status="approved")):
            result = self.run_exp(sys.executable, "-c", "exit()", card_over=change)
            self.assertEqual(result.returncode, 2)
            self.assertFalse((self.d / "runs").exists())

    def test_successful_run_with_metrics_is_valid_and_hashes_match(self):
        metrics = self.d / "metrics.json"
        r = self.run_exp(sys.executable, "-c", f"open(r'{metrics}','w').write('{{\"acc\": 0.9}}'); print('ok')",
                         extra=("--metric-file", metrics))
        self.assertEqual(r.returncode, 0, r.stderr)
        path, m = self.manifest(r)
        self.assertEqual(m["exit_code"], 0)
        self.assertFalse(m["timed_out"])
        self.assertEqual(sorted(a["kind"] for a in m["artifacts"]), ["log", "metrics"])
        self.assertTrue(m["code_identity"]["src_tree_sha256"] and m["code_identity"]["configs_tree_sha256"])
        self.assertEqual(m["data_identity"]["seed_protocol"], {"seeds": [1]})
        self.assertEqual(rm.validate_manifest(m), [])
        self.assertIn("ok", Path(m["log_path"]).read_text(encoding="utf-8") if Path(m["log_path"]).is_absolute()
                      else (self.d / m["log_path"]).read_text(encoding="utf-8"))
        self.assertEqual(cli("validate", path, "--check-files", "--base", self.d, cwd=self.d).returncode, 0)

    def test_not_a_git_checkout_makes_manifest_partial(self):
        r = self.run_exp(sys.executable, "-c", "print(1)", extra=("--metric-file", self._metric()))
        _, m = self.manifest(r)
        if m["code_identity"]["commit"] is None:     # temp dir is not a repo
            self.assertEqual(m["manifest_completeness"], "PARTIAL")
            self.assertTrue(any("git_commit" in x for x in m["missing_declarations"]))
            self.assertIn("completeness=PARTIAL", r.stdout)

    def _metric(self):
        p = self.d / "m.json"
        p.write_text("{}", encoding="utf-8")
        return p

    def test_failed_command_is_recorded_not_hidden(self):
        r = self.run_exp(sys.executable, "-c", "import sys; print('boom'); sys.exit(3)")
        self.assertEqual(r.returncode, 0)             # a manifest was written
        _, m = self.manifest(r)
        self.assertEqual(m["exit_code"], 3)
        self.assertIn("raw_metrics_artifact", m["missing_declarations"])   # paper-eligible card, no metrics

    def test_timeout_is_recorded(self):
        r = self.run_exp(sys.executable, "-c", "import time; time.sleep(30)", extra=("--timeout-seconds", "1"))
        _, m = self.manifest(r)
        self.assertTrue(m["timed_out"])
        self.assertEqual(m["exit_code"], 124)

    def test_unapproved_card_is_refused_and_nothing_runs(self):
        marker = self.d / "ran.txt"
        r = self.run_exp(sys.executable, "-c", f"open(r'{marker}','w').write('x')", card_over={"approved": False})
        self.assertEqual(r.returncode, 2)
        self.assertIn("not approved", r.stderr)
        self.assertFalse(marker.exists())
        self.assertFalse((self.d / "runs").exists())

    def test_missing_declared_metric_file_is_listed(self):
        r = self.run_exp(sys.executable, "-c", "print(1)", extra=("--metric-file", self.d / "nope.json"))
        _, m = self.manifest(r)
        self.assertTrue(any(x.startswith("declared_metrics_not_found") for x in m["missing_declarations"]))
        self.assertEqual(m["manifest_completeness"], "PARTIAL")

    def test_missing_seed_protocol_and_datasets_are_flagged(self):
        r = self.run_exp(sys.executable, "-c", "print(1)", card_over={"seed_protocol": {}, "datasets": []})
        _, m = self.manifest(r)
        self.assertIn("seed_protocol", m["missing_declarations"])
        self.assertIn("datasets", m["missing_declarations"])

    def test_command_that_cannot_start_is_recorded(self):
        r = self.run_exp("definitely-not-a-real-binary-xyz")
        _, m = self.manifest(r)
        self.assertEqual(m["exit_code"], 127)

    def test_no_command_is_an_error(self):
        r = cli("run", "--card", self.card, "--run-root", self.d / "runs", cwd=self.d)
        self.assertEqual(r.returncode, 2)


class ValidateTests(Base):
    def good(self):
        r = self.run_exp(sys.executable, "-c", "print(1)", extra=("--metric-file", self._metric()))
        return self.manifest(r)

    _metric = RunTests._metric

    def test_tampered_log_is_detected(self):
        path, m = self.good()
        log = self.d / m["log_path"] if not Path(m["log_path"]).is_absolute() else Path(m["log_path"])
        log.write_text("edited after the fact\n", encoding="utf-8")
        r = cli("validate", path, "--check-files", "--base", self.d, cwd=self.d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("hash mismatch", r.stdout)

    def test_structural_errors(self):
        _, m = self.good()
        for mutate, expect in [
            (lambda x: x.pop("command"), "missing field `command`"),
            (lambda x: x.update(command=[]), "command must be"),
            (lambda x: x.update(card_sha256="abc"), "card_sha256"),
            (lambda x: x.update(exit_code="0"), "exit_code"),
            (lambda x: x.update(artifacts=[]), "artifacts must be"),
            (lambda x: x.update(manifest_completeness="COMPLETE", missing_declarations=["x"]), "COMPLETE manifest"),
            (lambda x: x.update(manifest_completeness="PARTIAL", missing_declarations=[]), "PARTIAL manifest"),
        ]:
            bad = json.loads(json.dumps(m))
            mutate(bad)
            errors = rm.validate_manifest(bad)
            self.assertTrue(any(expect in e for e in errors), (expect, errors))

    def test_validate_exit_codes(self):
        self.assertEqual(cli("validate", self.d / "missing.json").returncode, 2)
        bad = self.d / "bad.json"
        bad.write_text("{}", encoding="utf-8")
        self.assertEqual(cli("validate", bad).returncode, 1)

    def test_help(self):
        self.assertEqual(cli("--help").returncode, 0)
        self.assertEqual(cli("run", "--help").returncode, 0)


if __name__ == "__main__":
    unittest.main()
