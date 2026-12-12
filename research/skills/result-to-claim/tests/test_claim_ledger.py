import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "claim_ledger.py"


def run(*args):
    cp = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout, cp.stderr


BASE = dict(
    claim_id="C1", claim="X improves accuracy on Z", n_datasets="1", n_seeds="5", value="85.3",
    evidence_pointer="results/main.json#acc", raw_output_read="Y", eval_type="real_gt", integrity_status="pass",
    verdict="partial", confidence="medium", supports="s", does_not_support="d", missing_evidence="m",
    revision="weaken", next_step="experiment-plan", reason="",
)


class LedgerTests(unittest.TestCase):
    def test_json_metric_path_binds_value_to_key(self):
        (self.root / "results/main.json").write_text(json.dumps(
            {"em": {"R": 41.2, "B": 38.7}, "latency_ms": {"setting_A": {"R": 120}}}))
        for key, value, expected in (("em", "41.2", 0), ("em", "120", 1), ("em.R", "38.7", 1),
                                     ("em.R", "41.2", 0), ("latency_ms.setting_A.R", "120", 0),
                                     ("latency_ms.setting_A.R", "120%", 1)):
            path = self.ledger(dict(evidence_pointer="results/main.json#" + key, value=value))
            code, out, _ = run("validate", path, "--root", self.root)
            self.assertEqual(code, expected, out)

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = Path(self.td.name)
        (self.root / "results").mkdir()
        (self.root / "results" / "main.json").write_text(json.dumps({"acc": 0.853}), encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def ledger(self, *overrides):
        p = self.root / "ledger.csv"
        fields = list(BASE.keys())
        with p.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            for i, o in enumerate(overrides):
                row = dict(BASE, claim_id=f"C{i+1}")
                row.update(o)
                w.writerow(row)
        return p

    def test_init_then_validate_template_example(self):
        out = self.root / "t.csv"
        self.assertEqual(run("init", out)[0], 0)
        self.assertEqual(run("init", out)[0], 2)  # refuses to overwrite
        (self.root / "results").mkdir(exist_ok=True)
        code, text, _ = run("validate", out, "--root", self.root)
        self.assertEqual(code, 0, text)

    def test_clean_ledger(self):
        code, out, _ = run("validate", self.ledger({}), "--root", self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("validate: ok", out)

    def test_yes_without_pointer_or_read(self):
        code, out, _ = run("validate", self.ledger({"verdict": "yes", "evidence_pointer": "", "raw_output_read": "N"}), "--root", self.root)
        self.assertEqual(code, 1)
        self.assertIn("without evidence_pointer", out)
        self.assertIn("raw_output_read=Y", out)

    def test_pointer_to_missing_file_and_wrong_value(self):
        p = self.ledger({"evidence_pointer": "results/gone.json"}, {"value": "99.9"}, {"evidence_pointer": "results/main.json#bleu"})
        code, out, _ = run("validate", p, "--root", self.root)
        self.assertEqual(code, 1)
        self.assertIn("file not found", out)
        self.assertIn("evidence_not_found", out)
        self.assertIn("key 'bleu'", out)

    def test_integrity_fail_rules(self):
        p = self.ledger({"verdict": "yes", "integrity_status": "fail", "confidence": "medium"})
        code, out, _ = run("validate", p, "--root", self.root)
        self.assertEqual(code, 1)
        self.assertIn("yes while integrity_status is fail", out)
        self.assertIn("requires low confidence", out)

    def test_no_needs_reason_and_yes_low_confidence(self):
        p = self.ledger({"verdict": "no", "reason": ""}, {"verdict": "yes", "confidence": "low"})
        code, out, _ = run("validate", p, "--root", self.root)
        self.assertEqual(code, 1)
        self.assertIn("no without a reason", out)
        self.assertIn("yes with low confidence", out)

    def test_proxy_cap(self):
        p = self.ledger({"verdict": "yes", "eval_type": "synthetic_proxy", "revision": ""})
        code, out, _ = run("validate", p, "--root", self.root)
        self.assertEqual(code, 1)
        self.assertIn("caps the claim", out)

    def test_scope_warning_and_strict(self):
        p = self.ledger({"claim": "X robustly improves accuracy across settings"})
        code, out, _ = run("validate", p, "--root", self.root)
        self.assertEqual(code, 0)
        self.assertIn("WARN", out)
        code, _, _ = run("validate", p, "--root", self.root, "--strict")
        self.assertEqual(code, 1)

    def test_review_unavailable_rows_pass_through(self):
        p = self.ledger({"verdict": "REVIEW_UNAVAILABLE", "evidence_pointer": "", "confidence": ""})
        self.assertEqual(run("validate", p, "--root", self.root)[0], 0)

    def test_usage_errors(self):
        self.assertEqual(run("validate", self.root / "nope.csv", "--root", self.root)[0], 2)
        bad = self.root / "bad.csv"
        bad.write_text("a,b\n1,2\n", encoding="utf-8")
        self.assertEqual(run("validate", bad, "--root", self.root)[0], 2)


if __name__ == "__main__":
    unittest.main()
