import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "gap_matrix_check.py"
GAP_COLS = ["evidence_type", "claim_ids", "current_status", "venue_commonality", "claim_relevance", "reviewer_risk",
            "expected_information_gain", "estimated_cost", "recommendation", "reason"]
PAPER_COLS = ["paper_id", "title", "venue_year", "source", "search_date", "relevance", "chosen_because", "read_scope"]


def run(*args):
    cp = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout, cp.stderr


def write(path, cols, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def gap(**o):
    row = dict(evidence_type="extra dataset", claim_ids="C1", current_status="MISSING", venue_commonality="HIGH",
               claim_relevance="HIGH", reviewer_risk="HIGH", expected_information_gain="HIGH", estimated_cost="MEDIUM",
               recommendation="P1", reason="why")
    row.update(o)
    return row


def papers(n):
    return [dict(paper_id=f"P{i}", title="t", venue_year="V 2026", source="http://x", search_date="2026-11-19",
                 relevance="HIGH", chosen_because="same task", read_scope="full-text") for i in range(n)]


class GapTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.d = Path(self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def files(self, gap_rows, n_papers=6):
        write(self.d / "g.csv", GAP_COLS, gap_rows)
        write(self.d / "p.csv", PAPER_COLS, papers(n_papers))
        return self.d / "g.csv", self.d / "p.csv"

    def test_clean(self):
        g, p = self.files([gap()])
        code, out, _ = run("validate", g, "--papers", p)
        self.assertEqual(code, 0, out)

    def test_shipped_templates_are_valid(self):
        code, out, _ = run("validate", SKILL / "assets" / "evidence-gap-matrix.csv")
        self.assertEqual(code, 0, out)

    def test_too_few_papers_and_bad_date(self):
        write(self.d / "g.csv", GAP_COLS, [gap()])
        ps = papers(3)
        ps[0]["search_date"] = "yesterday"
        write(self.d / "p.csv", PAPER_COLS, ps)
        code, out, _ = run("validate", self.d / "g.csv", "--papers", self.d / "p.csv")
        self.assertEqual(code, 1)
        self.assertIn("need at least 5", out)
        self.assertIn("YYYY-MM-DD", out)

    def test_claim_relevance_dominates(self):
        g, p = self.files([
            gap(evidence_type="common but irrelevant", claim_relevance="LOW", claim_ids="", recommendation="P2", venue_commonality="HIGH"),
            gap(evidence_type="no claim", claim_ids="", claim_relevance="MEDIUM", recommendation="P1"),
            gap(evidence_type="done", current_status="COMPLETE", recommendation="P1"),
            gap(evidence_type="weak p1", claim_relevance="MEDIUM", reviewer_risk="LOW", recommendation="P1"),
            gap(evidence_type="costly", estimated_cost="HIGH", expected_information_gain="LOW", recommendation="P2", claim_relevance="MEDIUM"),
        ])
        code, out, _ = run("validate", g, "--papers", p)
        self.assertEqual(code, 1)
        for needle in ("LOW claim relevance cannot be P2", "no claim_ids but recommended P1", "must be SKIP",
                       "P1 needs HIGH", "HIGH cost with LOW information gain"):
            self.assertIn(needle, out)

    def test_empty_reason_and_bad_enum(self):
        g, p = self.files([gap(reason="", reviewer_risk="MAYBE")])
        code, out, _ = run("validate", g, "--papers", p)
        self.assertEqual(code, 1)
        self.assertIn("empty reason", out)
        self.assertIn("reviewer_risk", out)

    def test_summary_orders_by_priority(self):
        g, _ = self.files([gap(evidence_type="b", recommendation="SKIP", claim_relevance="LOW", claim_ids=""), gap(evidence_type="a")])
        code, out, _ = run("summary", g)
        self.assertEqual(code, 0)
        self.assertLess(out.index("a "), out.index("b "))

    def test_usage_errors(self):
        self.assertEqual(run("validate", self.d / "nope.csv")[0], 2)
        bad = self.d / "bad.csv"
        bad.write_text("x,y\n1,2\n", encoding="utf-8")
        self.assertEqual(run("validate", bad)[0], 2)


if __name__ == "__main__":
    unittest.main()
