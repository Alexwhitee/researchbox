"""Tests for scripts/validate_cards.py. Run: python -I tests/test_validate_cards.py"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "validate_cards.py"
EXAMPLE = SKILL / "assets" / "example" / "cards.json"

sys.path.insert(0, str(SKILL / "scripts"))
import validate_cards as vc  # noqa: E402


def base():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def card(data, cid):
    return next(c for c in data["cards"] if c["id"] == cid)


def errs(data):
    return vc.validate(data)[0]


def has(messages, fragment):
    return any(fragment in m for m in messages)


class ValidateRules(unittest.TestCase):
    def test_invalid_plan_never_advertises_jobs(self):
        for change in ({"approval": {}}, {"dependencies": ["E0999"]}, {"dependencies": [5]},
                       {"approved": False}, {"card_status": "draft"}):
            data = base()
            card(data, "E0002").update(change)
            e, _, summary = vc.validate(data)
            self.assertTrue(e, change)
            self.assertEqual(summary["runnable_now"], [])
        for field in ("wall_hours", "api_cost", "gpu_hours"):
            for value in (-1, float("nan"), float("inf"), True):
                data = base()
                card(data, "E0002")["budget"][field] = value
                self.assertTrue(errs(data), (field, value))
                data = base()
                data["budget"][field] = value
                self.assertTrue(errs(data), (field, value))

    def test_anti_claim_required_for_strict_handoff(self):
        data = base()
        for value in (None, " ", "TBD", "<explanation>", data["claims"][0]["statement"]):
            data["claims"][0]["anti_claim"] = value
            errors, warnings, _ = vc.validate(data)
            self.assertEqual(errors, [])
            self.assertTrue(has(warnings, "anti_claim"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cards.json"
            del data["claims"][0]["anti_claim"]
            path.write_text(json.dumps(data), encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(path), "--strict", "--json"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertFalse(json.loads(result.stdout)["ok"])
            self.assertEqual(json.loads(result.stdout)["summary"]["runnable_now"], [])

    def test_example_is_clean(self):
        e, w, s = vc.validate(base())
        self.assertEqual(e, [])
        self.assertEqual(s["runnable_now"], ["E0002"])

    def test_approved_without_stop_condition_fails(self):
        d = base()
        card(d, "E0002")["stop_condition"] = ""
        self.assertTrue(has(errs(d), "E0002: 'stop_condition' is empty"))
        d = base()
        card(d, "E0002")["stop_condition"] = "TBD"
        self.assertTrue(has(errs(d), "requires a real stop_condition"))

    def test_draft_placeholder_stop_condition_is_allowed_but_empty_is_not(self):
        d = base()
        card(d, "E0004")["stop_condition"] = "TBD"
        self.assertEqual(errs(d), [])
        card(d, "E0004")["stop_condition"] = ""
        self.assertTrue(has(errs(d), "E0004"))

    def test_approved_needs_approver_and_date(self):
        d = base()
        card(d, "E0002")["approval"] = {"approved_by": None, "approved_at": None}
        self.assertTrue(has(errs(d), "needs approval.approved_by"))

    def test_approved_needs_acceptance_and_rejection(self):
        d = base()
        card(d, "E0002")["completion_contract"]["rejection_condition"] = "..."
        self.assertTrue(has(errs(d), "completion_contract.rejection_condition"))

    def test_cheap_or_debug_cannot_be_formal(self):
        d = base()
        card(d, "E0004")["mode"] = "cheap_evaluation"
        self.assertTrue(has(errs(d), "can never be formal claim evidence"))

    def test_unknown_claim(self):
        d = base()
        card(d, "E0002")["claim_id"] = "C9"
        self.assertTrue(has(errs(d), "not a declared claim"))

    def test_duplicate_and_bad_id(self):
        d = base()
        card(d, "E0004")["id"] = "E0002"
        self.assertTrue(has(errs(d), "duplicate card id"))
        d = base()
        card(d, "E0004")["id"] = "X1"
        self.assertTrue(has(errs(d), "id must look like E0001"))

    def test_missing_field(self):
        d = base()
        del card(d, "E0004")["metrics"]
        self.assertTrue(has(errs(d), "missing field 'metrics'"))

    def test_unknown_dependency_and_cycle(self):
        d = base()
        card(d, "E0004")["dependencies"] = ["E0099"]
        self.assertTrue(has(errs(d), "does not exist"))
        d = base()
        card(d, "E0001")["dependencies"] = ["E0002"]
        self.assertTrue(has(errs(d), "dependency cycle"))

    def test_ablation_needs_unlock_and_p0_dependency(self):
        d = base()
        del card(d, "E0003")["unlock_condition"]
        self.assertTrue(has(errs(d), "unlock_condition"))
        d = base()
        card(d, "E0003")["dependencies"] = []
        self.assertTrue(has(errs(d), "must depend on a P0 card"))

    def test_ablation_cannot_start_before_main_result_done(self):
        d = base()
        c = card(d, "E0003")
        c["status"] = "approved"
        c["approval"] = {"approved_by": "author", "approved_at": "2026-01-03"}
        card(d, "E0002")["status"] = "running"
        self.assertTrue(has(errs(d), "not completed/audited"))
        card(d, "E0002")["status"] = "completed"
        self.assertEqual(errs(d), [])

    def test_budget_overrun(self):
        d = base()
        d["budget"]["gpu_hours"] = 10
        self.assertTrue(has(errs(d), "exceeds declared total"))

    def test_seed_warning(self):
        d = base()
        card(d, "E0002")["seed_protocol"] = {}
        e, w, _ = vc.validate(d)
        self.assertEqual(e, [])
        self.assertTrue(has(w, "without seeds"))

    def test_claim_without_card_warns(self):
        d = base()
        d["cards"] = [c for c in d["cards"] if c["claim_id"] != "C2"]
        e, w, _ = vc.validate(d)
        self.assertTrue(has(w, "claim C2 has no experiment card"))

    def test_empty_inputs(self):
        self.assertTrue(errs({}))
        self.assertTrue(errs([]))


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args],
                              capture_output=True, text=True, encoding="utf-8")

    def test_ok_exit_zero(self):
        r = self.run_cli(str(EXAMPLE))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("validate: ok", r.stdout)

    def test_error_exit_one_and_json(self):
        d = base()
        card(d, "E0002")["stop_condition"] = ""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "c.json"
            p.write_text(json.dumps(d), encoding="utf-8")
            r = self.run_cli(str(p), "--json")
            self.assertEqual(r.returncode, 1)
            self.assertFalse(json.loads(r.stdout)["ok"])

    def test_strict_fails_on_warning(self):
        d = base()
        card(d, "E0002")["seed_protocol"] = {}
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "c.json"
            p.write_text(json.dumps(d), encoding="utf-8")
            self.assertEqual(self.run_cli(str(p)).returncode, 0)
            self.assertEqual(self.run_cli(str(p), "--strict").returncode, 1)

    def test_missing_and_bad_json_exit_two(self):
        self.assertEqual(self.run_cli("no-such-file.json").returncode, 2)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.json"
            p.write_text("{not json", encoding="utf-8")
            self.assertEqual(self.run_cli(str(p)).returncode, 2)

    def test_yaml_roundtrip_when_pyyaml_present(self):
        try:
            import yaml
        except ModuleNotFoundError:
            self.skipTest("PyYAML not installed")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "c.yaml"
            p.write_text(yaml.safe_dump(base(), allow_unicode=True), encoding="utf-8")
            r = self.run_cli(str(p))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
