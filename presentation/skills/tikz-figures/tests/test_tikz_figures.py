"""Offline tests for tikz-figures. Run: python -I tests/test_tikz_figures.py
No TeX engine is needed (and none is exercised: compile verification is NOT covered here)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
S = SKILL / "scripts"
BS = chr(92)  # backslash and newline are built with chr() so the sample stays readable
NL = chr(10)
SLOPE = NL.join([
    BS + "begin{tikzpicture}",
    BS + "node[draw] (a) at (0,0) {A};",
    BS + "draw[->] (0.5,0.0) -- (1.0,0.3) -- (3.5,0.0);",
    BS + "end{tikzpicture}",
]) + NL
GOOD = SKILL / "assets" / "by-construction-examples" / "pipeline-by-construction-GOOD.tex"


def run(*args, cwd=None):
    return subprocess.run([sys.executable, "-I", *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", cwd=cwd)


class Scripts(unittest.TestCase):
    def test_help_exits_zero(self):
        for s in sorted(S.glob("*.py")):
            r = run(s, "--help")
            self.assertEqual(r.returncode, 0, f"{s.name}: {r.stderr[-300:]}")

    def test_validator_flags_micro_slope(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "s.tex"
            f.write_text(SLOPE, encoding="utf-8")
            r = run(S / "tikz-validator.py", f)
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("micro-slope", r.stdout)

    def test_validator_passes_good_example(self):
        self.assertEqual(run(S / "tikz-validator.py", GOOD).returncode, 0)

    def test_lint_static_only(self):
        r = run(S / "lint.py", GOOD, "--no-compile")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("compilation NOT verified", r.stdout)

    def test_lint_missing_file(self):
        self.assertEqual(run(S / "lint.py", "does-not-exist.tex").returncode, 2)

    def test_lint_fails_on_hard_issue(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "s.tex"
            f.write_text(SLOPE, encoding="utf-8")
            self.assertEqual(run(S / "lint.py", f, "--no-compile").returncode, 1)


class Library(unittest.TestCase):
    def test_catalog_paths_exist(self):
        cat = json.loads((SKILL / "assets/library/catalog.json").read_text(encoding="utf-8"))
        self.assertGreater(len(cat), 60)
        for it in cat:
            self.assertTrue((SKILL / "assets/library" / it["path"]).is_dir(), it["id"])

    def test_find_and_copy(self):
        r = run(S / "find_library.py", "flowchart", "--type", "template")
        self.assertEqual(r.returncode, 0)
        self.assertIn("flowchart", r.stdout)
        with tempfile.TemporaryDirectory() as d:
            r = run(S / "find_library.py", "--id", "flowchart", "--copy", Path(d) / "figures")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((Path(d) / "figures" / "flowchart.tex").is_file())

    def test_show_prints_edit_contract(self):
        r = run(S / "find_library.py", "--id", "flowchart", "--show")
        self.assertIn("edit_contract", r.stdout)
        self.assertIn("parameters", r.stdout)

    def test_unknown_id(self):
        self.assertEqual(run(S / "find_library.py", "--id", "no-such-item").returncode, 1)

    def test_library_stays_read_only_after_copy(self):
        before = sorted(p.name for p in (SKILL / "assets/library/templates/flowchart").iterdir())
        with tempfile.TemporaryDirectory() as d:
            run(S / "find_library.py", "--id", "flowchart", "--copy", d)
        after = sorted(p.name for p in (SKILL / "assets/library/templates/flowchart").iterdir())
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
