#!/usr/bin/env python3
"""Offline preflight tests; never call a model."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import doctor


class FirstUseBasics(unittest.TestCase):
    def test_current_installed_bundle_and_stdlib(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "README.md").write_text("# demo", encoding="utf-8")
            report = doctor.inspect(ROOT, Path(td), ("json",))
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["python"], sys.executable)

    def test_missing_bundle_repo_and_module_are_actionable(self):
        with tempfile.TemporaryDirectory() as temp:
            report = doctor.inspect(Path(temp), Path(temp) / "missing", ("rigorpilot_nonexistent_module_xyz",))
            self.assertFalse(report["ok"])
            failures = [item for item in report["checks"] if not item["ok"]]
            self.assertTrue(all(item["next_action"]["en"] and item["next_action"]["zh"] for item in failures))
            self.assertIn("module:rigorpilot_nonexistent_module_xyz", [item["check"] for item in failures])

    def test_no_dotted_module_import(self):
        with self.assertRaises(ValueError):
            doctor.inspect(ROOT, modules=("json.decoder",))

    def test_timeout_help_preserves_orchestrator_finalization(self):
        orchestrator = ROOT / "scripts/orchestrate_repro.py"
        result = subprocess.run(
            [sys.executable, str(orchestrator), "--help"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertIn("Target-command timeout", result.stdout)
        self.assertIn("equal or shorter external timeout", result.stdout)
        self.assertIn("terminal evidence finalization", result.stdout)


if __name__ == "__main__":
    unittest.main()
