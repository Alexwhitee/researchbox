"""Tests for integrity_tools.py (run: python -I tests/test_tools.py)."""

from __future__ import annotations

import csv
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
TOOL = SKILL / "scripts" / "integrity_tools.py"
EXAMPLE = SKILL / "assets" / "example"


def run(*args):
    p = subprocess.run([sys.executable, "-I", str(TOOL), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


def write_ledger(path: Path, rows):
    fields = ["claim_id", "file", "line", "section", "kind", "high_impact", "text", "cite_keys",
              "read_scope", "source_file", "source_version", "verdict", "evidence_pointer",
              "evidence_quote", "notes"]
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


class ExtractTests(unittest.TestCase):
    def test_extract_finds_cited_numeric_causal_and_strength(self):
        code, out, _ = run("extract", EXAMPLE / "paper.tex")
        self.assertEqual(code, 0)
        rows = list(csv.DictReader(io.StringIO(out)))
        texts = " ".join(r["text"] for r in rows)
        self.assertIn("41.7%", texts)            # \% unescaped
        self.assertNotIn("\\%", texts)
        kinds = {r["claim_id"]: r["kind"] for r in rows}
        self.assertTrue(any("causal" in k for k in kinds.values()))
        self.assertTrue(any("strength" in k for k in kinds.values()))
        keys = [r["cite_keys"] for r in rows]
        self.assertIn("lee2021;kim2022", keys)

    def test_definition_and_bibliography_skipped(self):
        code, out, _ = run("extract", EXAMPLE / "paper.tex")
        self.assertNotIn("We define tail latency", out)
        self.assertNotIn("Lee. 2021", out)

    def test_abstract_claims_are_high_impact(self):
        _, out, _ = run("extract", EXAMPLE / "paper.tex")
        rows = list(csv.DictReader(io.StringIO(out)))
        self.assertTrue(all(r["high_impact"] == "Y" for r in rows if r["section"] == "abstract"))

    def test_missing_file_exit_2(self):
        self.assertEqual(run("extract", "nope.tex")[0], 2)


class ValidateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "src.txt").write_text("The method reduces error by 12 percent on trace A.", encoding="utf-8")

    def base(self, **kw):
        row = {"claim_id": "C001", "kind": "cited", "high_impact": "Y", "text": "t", "cite_keys": "k",
               "read_scope": "full-text", "source_file": "src.txt", "verdict": "supported",
               "evidence_pointer": "sec 2", "evidence_quote": "reduces error by 12 percent"}
        row.update(kw)
        return row

    def check(self, row, *extra):
        p = self.tmp / "l.csv"
        write_ledger(p, [row])
        return run("validate", p, *extra)

    def test_example_ledger_valid_against_sources(self):
        code, out, _ = run("validate", EXAMPLE / "ledger.csv", "--source-dir", EXAMPLE / "sources")
        self.assertEqual(code, 0, out)

    def test_good_row_passes_with_quote_check(self):
        self.assertEqual(self.check(self.base(), "--source-dir", self.tmp)[0], 0)

    def test_supported_without_quote_rejected(self):
        code, out, _ = self.check(self.base(evidence_quote=""))
        self.assertEqual(code, 1)
        self.assertIn("without an evidence_quote", out)

    def test_supported_without_pointer_rejected(self):
        self.assertEqual(self.check(self.base(evidence_pointer=""))[0], 1)

    def test_fabricated_quote_rejected(self):
        code, out, _ = self.check(self.base(evidence_quote="improves error by 99 percent"),
                                  "--source-dir", self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("not found verbatim", out)

    def test_abstract_only_numeric_claim_rejected(self):
        code, out, _ = self.check(self.base(read_scope="abstract-only", kind="cited|numeric"))
        self.assertEqual(code, 1)
        self.assertIn("full text", out)

    def test_abstract_only_plain_claim_warns_only(self):
        code, out, _ = self.check(self.base(read_scope="abstract-only", kind="cited"))
        self.assertEqual(code, 0)
        self.assertIn("warning", out)

    def test_supported_needs_read_scope(self):
        self.assertEqual(self.check(self.base(read_scope=""))[0], 1)

    def test_uncited_supported_needs_own_results(self):
        self.assertEqual(self.check(self.base(cite_keys="", read_scope="full-text"))[0], 1)
        self.assertEqual(self.check(self.base(cite_keys="", read_scope="own-results"))[0], 0)

    def test_unsupported_and_cannot_check_need_notes(self):
        self.assertEqual(self.check(self.base(verdict="unsupported", evidence_quote="", evidence_pointer=""))[0], 1)
        row = self.base(verdict="cannot-check", read_scope="none", evidence_quote="", evidence_pointer="",
                        notes="paywalled; PDF requested")
        self.assertEqual(self.check(row)[0], 0)

    def test_unknown_verdict_rejected(self):
        self.assertEqual(self.check(self.base(verdict="verified"))[0], 1)

    def test_require_complete(self):
        row = self.base(verdict="")
        self.assertEqual(self.check(row)[0], 0)
        self.assertEqual(self.check(row, "--require-complete")[0], 1)

    def test_duplicate_ids(self):
        p = self.tmp / "d.csv"
        write_ledger(p, [self.base(), self.base()])
        self.assertEqual(run("validate", p)[0], 1)


class NumbersAndReuseTests(unittest.TestCase):
    def test_numbers_flags_headline_only_number(self):
        code, out, _ = run("numbers", EXAMPLE / "paper.tex")
        self.assertEqual(code, 1)
        self.assertIn("41.7", out)
        self.assertNotIn("headline number 18.3", out)

    def test_reuse_finds_copied_run_and_ignores_unrelated(self):
        tmp = Path(tempfile.mkdtemp())
        shared = "the proposed scheduler partitions each request queue into shards and routes by tail latency estimate"
        (tmp / "a.tex").write_text(f"Intro text here. We note that {shared} before dispatch.\n", encoding="utf-8")
        (tmp / "b.txt").write_text(f"Earlier paper said {shared} in all cases.\n", encoding="utf-8")
        (tmp / "c.txt").write_text("Completely different sentence about unrelated topics and more words here.\n", encoding="utf-8")
        code, out, _ = run("reuse", tmp / "a.tex", "--against", tmp / "b.txt")
        self.assertEqual(code, 1)
        self.assertIn("shared words", out)
        self.assertEqual(run("reuse", tmp / "a.tex", "--against", tmp / "c.txt")[0], 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
