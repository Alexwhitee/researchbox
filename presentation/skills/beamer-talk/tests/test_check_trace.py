"""Tests for scripts/check_trace.py (run: python -I tests/test_check_trace.py)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "check_trace.py"
FX = Path(__file__).resolve().parent / "fixtures"


def run(*args):
    cp = subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout, cp.stderr


class TraceTests(unittest.TestCase):
    def test_tex_flags_planted_problems_only(self):
        code, out, _ = run("--slides", str(FX / "deck.tex"), "--source", str(FX / "paper.tex"), "--json")
        self.assertEqual(code, 1)
        items = {(f["kind"], f["item"]) for f in json.loads(out)["findings"]}
        self.assertIn(("NUMBER", "12.5"), items)
        self.assertIn(("NUMBER", "1500"), items)
        self.assertIn(("NUMBER", "99.9"), items)  # source copy was in a LaTeX comment
        self.assertTrue(any(k == "EQUATION" and "|" in i for k, i in items))
        self.assertNotIn(("NUMBER", "87.5"), items)
        self.assertNotIn(("NUMBER", "1200"), items)  # matches 1,200
        self.assertFalse(any(i in ("3", "2", "7") for _, i in items))  # labels and small ints skipped
        self.assertEqual(sum(1 for k, _ in items if k == "EQUATION"), 1)  # the correct equation matches

    def test_markdown_percent_not_treated_as_comment(self):
        code, out, _ = run("--slides", str(FX / "deck.md"), "--source", str(FX / "paper.md"), "--json")
        self.assertEqual(code, 1)
        items = {f["item"] for f in json.loads(out)["findings"]}
        self.assertEqual(items, {"6.3"})

    def test_figure_check_and_missing_file(self):
        code, out, _ = run("--slides", str(FX / "deck.tex"), "--source", str(FX / "paper.tex"), "--check-figures")
        self.assertIn("[FIGURE]", out)
        code, _, err = run("--slides", str(FX / "nope.tex"), "--source", str(FX / "paper.tex"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
