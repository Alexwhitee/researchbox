import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_scan.py"


def run(*args):
    cp = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout, cp.stderr


class AuditScanTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = Path(self.td.name)
        (self.root / "results").mkdir()
        (self.root / "results" / "main.json").write_text(json.dumps({"acc": 0.853, "f1": 71.24, "runs": [1, 2, 3]}), encoding="utf-8")
        (self.root / "results" / "table.csv").write_text("method,acc\nours,85.3\nbase,80.1\n", encoding="utf-8")
        (self.root / "results" / "train.log").write_text("epoch 3 loss 0.4123\n", encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def claims(self, rows):
        p = self.root / "claims.csv"
        with p.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "value", "source", "key"])
            w.writerows(rows)
        return p

    def test_evidence_verified_and_scaled(self):
        p = self.claims([
            ["c1", "85.3", "results/main.json", "acc"],   # stored as 0.853
            ["c2", "85.3%", "results/table.csv", ""],
            ["c3", "71.24", "results/main.json", ""],
            ["c4", "0.4123", "results/*.log", ""],
        ])
        code, out, _ = run("evidence", p, "--root", self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("verified=4", out)

    def test_evidence_not_found_and_missing(self):
        p = self.claims([
            ["c1", "92.1", "results/main.json", ""],
            ["c2", "85.3", "results/nope.json", ""],
            ["c3", "85.3", "results/main.json", "bleu"],
        ])
        code, out, _ = run("evidence", p, "--root", self.root, "--json")
        self.assertEqual(code, 1)
        data = json.loads(out)
        status = {r["id"]: r["status"] for r in data["results"]}
        self.assertEqual(status, {"c1": "value_not_found", "c2": "path_missing", "c3": "value_not_found"})

    def test_evidence_bad_csv_is_usage_error(self):
        p = self.root / "bad.csv"
        p.write_text("a,b\n1,2\n", encoding="utf-8")
        code, _, err = run("evidence", p, "--root", self.root)
        self.assertEqual(code, 2)
        self.assertIn("columns", err)

    def test_deadcode(self):
        (self.root / "eval.py").write_text(
            "def compute_accuracy(p, y):\n    return 1\n\n"
            "def boundary_score(p, y):\n    return 2\n\n"
            "def helper():\n    return compute_accuracy(1, 2)\n\nhelper()\n",
            encoding="utf-8",
        )
        code, out, _ = run("deadcode", self.root)
        self.assertEqual(code, 1)
        self.assertIn("boundary_score", out)
        self.assertNotIn("'compute_accuracy'", out)

    def test_normalize(self):
        (self.root / "m.py").write_text(
            "score = raw / np.max(pred_scores)\nother = a / b\n# x = y / pred.max()\nz = s / preds.mean()\n",
            encoding="utf-8",
        )
        code, out, _ = run("normalize", self.root)
        self.assertEqual(code, 1)
        self.assertIn("m.py:1", out)
        self.assertIn("m.py:4", out)
        self.assertNotIn("m.py:2", out)
        self.assertNotIn("m.py:3", out)

    def test_clean_dir_exit_zero(self):
        (self.root / "ok.py").write_text("def main():\n    return 0\n", encoding="utf-8")
        self.assertEqual(run("normalize", self.root)[0], 0)
        self.assertEqual(run("deadcode", self.root)[0], 0)

    def test_missing_dir_exit_two(self):
        self.assertEqual(run("deadcode", self.root / "nope")[0], 2)


if __name__ == "__main__":
    unittest.main()
