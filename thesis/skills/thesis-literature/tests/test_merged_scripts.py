#!/usr/bin/env python3
"""Tests for the merged thesis-literature helpers that are not covered by test_bib_search.py.

Run:  python -I tests/test_merged_scripts.py      (stdlib only)
The ported bib-search suite needs pytest:  python -I -m pytest -q tests
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL / "scripts"
EX = SKILL / "assets" / "example"


def run(script: str, *args: str, ok: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run(
        [sys.executable, "-I", str(SCRIPTS / script), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if ok and p.returncode != 0:
        raise AssertionError(f"{script} exit {p.returncode}: {p.stderr}")
    return p


class Dedupe(unittest.TestCase):
    def test_doi_and_title_year_duplicates_dropped_and_listed(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "m.bib"
            p = run("dedupe_bibtex.py", str(EX / "a.bib"), str(EX / "b.bib"), "-o", str(out))
            text = out.read_text(encoding="utf-8")
            self.assertIn("Zhang2020_vrp", text)
            self.assertNotIn("ZhangDup", text)      # same DOI behind a doi.org URL
            self.assertNotIn("DoeDup", text)        # same title+year, no DOI, braces/case differ
            self.assertIn("Wang2019_book", text)
            self.assertIn("same DOI", p.stdout)
            self.assertIn("same title+year", p.stdout)

    def test_dry_run_writes_nothing(self):
        p = run("dedupe_bibtex.py", str(EX / "a.bib"), str(EX / "b.bib"), "--dry-run")
        self.assertIn("kept=3", p.stdout)

    def test_string_blocks_kept_and_key_clash_reported(self):
        with tempfile.TemporaryDirectory() as d:
            a, b, out = Path(d) / "a.bib", Path(d) / "b.bib", Path(d) / "o.bib"
            a.write_text('@string{j = "J"}\n@article{k1, title={A}, year={2020}}\n', encoding="utf-8")
            b.write_text('@article{k1, title={B}, year={2021}}\n', encoding="utf-8")
            p = run("dedupe_bibtex.py", str(a), str(b), "-o", str(out))
            self.assertIn("@string", out.read_text(encoding="utf-8"))
            self.assertIn("citation key 'k1' reused", p.stdout)

    def test_missing_input_and_missing_output_fail(self):
        self.assertEqual(run("dedupe_bibtex.py", "/no/such.bib", "-o", "x.bib", ok=False).returncode, 1)
        self.assertEqual(run("dedupe_bibtex.py", str(EX / "a.bib"), ok=False).returncode, 2)


class ChineseSearch(unittest.TestCase):
    def test_chinese_title_found_and_claim_gets_cjk_overlap(self):
        p = run("search_bib.py", "--bib", str(EX / "a.bib"), "--query", "车辆路径",
                "--claim", "动态车辆路径问题的求解方法已有较多综述")
        res = json.loads(p.stdout)["results"]
        self.assertEqual(res[0]["key"], "Zhang2020_vrp")
        cs = res[0]["claim_support"]
        self.assertGreater(cs["cjk_bigram_overlap"], 0.5)
        self.assertIn("title", cs["matched_fields"])
        self.assertIn("NOT proof", cs["provenance"])

    def test_english_claim_has_no_cjk_fields(self):
        p = run("search_bib.py", "--bib", str(EX / "a.bib"), "--query", "forecasting",
                "--claim", "Mamba models forecast efficiently")
        cs = json.loads(p.stdout)["results"][0]["claim_support"]
        self.assertNotIn("cjk_bigram_overlap", cs)


class ZoteroScripts(unittest.TestCase):
    """No Zotero is available in CI: only the failure paths and offline helpers are tested."""

    def test_unreachable_zotero_exits_1_with_hint(self):
        p = run("zotero_searcher.py", "-q", "x", "--base-url", "http://127.0.0.1:1/api/", ok=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("Zotero", p.stderr)
        self.assertIn("search_bib.py", p.stderr)

    def test_export_requires_key_and_item(self):
        self.assertEqual(run("zotero_export_bibtex.py", "--bib-path", "x.bib", "--item-key", "A", ok=False).returncode, 2)

    def test_export_unreachable_leaves_no_file(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "sub" / "z.bib"
            p = run("zotero_export_bibtex.py", "--bib-path", str(target), "--item-key", "A",
                    "--api-key", "k", "--base-url", "http://127.0.0.1:1/api/", ok=False)
            self.assertEqual(p.returncode, 1)
            self.assertFalse(target.exists())

    def test_parse_results_and_append_unique(self):
        sys.path.insert(0, str(SCRIPTS))
        try:
            import zotero_export_bibtex as e
            import zotero_searcher as z
        finally:
            sys.path.pop(0)
        item = {"data": {"key": "K1", "title": "动态车辆路径",
                         "creators": [{"lastName": "张", "firstName": "三"}, {"name": "Org"}]}}
        self.assertEqual(z.parse_results([item])[0]["authors"], ["张, 三", "Org"])
        with tempfile.TemporaryDirectory() as d:
            p = str(Path(d) / "t.bib")
            blk = "@article{k1,\n title={x}\n}\n"
            r = e.append_unique_bibtex(p, [blk, blk, "@article{k2,\n title={y}\n}\n"])
            self.assertEqual((r["appended_blocks"], r["skipped_blocks"]), (2, 1))


if __name__ == "__main__":
    unittest.main(verbosity=1)
