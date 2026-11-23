"""Tests for literature-review-zh scripts. Run: python -I tests/test_scripts.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
FIX = SKILL / "tests" / "fixtures"


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


class ReviewScripts(unittest.TestCase):
    def test_help_for_every_script(self):
        for s in sorted(SCRIPTS.glob("*.py")):
            r = run(s.name, "--help")
            self.assertEqual(r.returncode, 0, f"{s.name}: {r.stderr[-300:]}")

    def test_counts_pass_and_fail(self):
        ok = run("validate_counts.py", "--tex", FIX / "review.tex", "--min-cites", 3, "--min-words", 50)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertTrue(json.loads(ok.stdout)["passed"])
        bad = run("validate_counts.py", "--tex", FIX / "review.tex", "--min-cites", 50)
        self.assertEqual(bad.returncode, 1)

    def test_counts_missing_file(self):
        self.assertEqual(run("validate_counts.py", "--tex", FIX / "nope.tex").returncode, 2)

    def test_review_tex_ok(self):
        r = run("validate_review_tex.py", "--tex", FIX / "review.tex", "--bib", FIX / "refs.bib")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_review_tex_missing_bib_key(self):
        with tempfile.TemporaryDirectory() as td:
            bib = Path(td) / "short.bib"
            bib.write_text("@article{a2020, title={A}, year={2020}}\n", encoding="utf-8")
            r = run("validate_review_tex.py", "--tex", FIX / "review.tex", "--bib", bib)
            self.assertNotEqual(r.returncode, 0)

    def test_subtopic_count(self):
        self.assertEqual(run("validate_subtopic_count.py", "--tex", FIX / "review.tex").returncode, 0)
        self.assertNotEqual(run("validate_subtopic_count.py", "--tex", FIX / "review.tex", "--min-subtopics", 5).returncode, 0)

    def test_process_leak_detected(self):
        self.assertEqual(run("validate_no_process_leakage.py", FIX / "review.tex").returncode, 0)
        self.assertEqual(run("validate_no_process_leakage.py", FIX / "leak.tex").returncode, 1)

    def test_evidence_cards_and_bib(self):
        with tempfile.TemporaryDirectory() as td:
            cards = Path(td) / "cards.jsonl"
            r = run("build_evidence_cards.py", "--input", FIX / "selected.jsonl", "--output", cards)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(len(cards.read_text(encoding="utf-8").strip().splitlines()), 2)
            bib = Path(td) / "o.bib"
            r = run("build_reference_bib_from_papers.py", "--input", FIX / "selected.jsonl", "--output", bib)
            self.assertEqual(r.returncode, 0, r.stderr)
            text = bib.read_text(encoding="utf-8")
            self.assertEqual(text.count("@article"), 2)
            self.assertNotIn(str(FIX), text, "absolute input path leaked into the bib header")


if __name__ == "__main__":
    unittest.main()
