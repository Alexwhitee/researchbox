"""Tests for survey-paper-writer scripts. Run: python tests/test_scripts.py (no TeX needed)."""

from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import survey_check as sc  # noqa: E402
import survey_scaffold as ss  # noqa: E402

TEX = r"""\documentclass{article}
\begin{document}
\begin{abstract}We survey things without any citation at all in this abstract text.\end{abstract}
\section{Introduction}
Graph methods are widely used~\cite{alpha2023,beta2021}. They scale well in practice today.
They also fail in several known regimes of the input. Nobody has studied this gap in depth yet.
\section{Taxonomy}
Methods split into two families~\cite{alpha2023}. The first family relies on sampling~\cite{gamma2019,missing2020}.
\bibliographystyle{plain}
\bibliography{ref}
\end{document}
"""
BIB = """@article{alpha2023, author={Alpha, A. and Beta, B.}, title={First Paper}, journal={J}, year={2023}}
@inproceedings{beta2021, author={Beta, B.}, title={Second Paper}, booktitle={Conf}, year={2021}}
@article{gamma2019, author={Gamma, G.}, title={First Paper}, year={2019}}
@article{unused2020, author={U, U.}, title={Unused}, journal={J}, year={2020}}
"""


class Check(unittest.TestCase):
    def test_analysis(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "main.tex").write_text(TEX, encoding="utf-8")
            (p / "ref.bib").write_text(BIB, encoding="utf-8")
            r = sc.analyze(p / "main.tex", p / "ref.bib", 3, 2025, 5)
            self.assertEqual(r["cited_not_in_bib"], ["missing2020"])
            self.assertEqual(r["in_bib_never_cited"], ["unused2020"])
            self.assertEqual(r["recent_share"], 0.33)  # of 3 cited keys with years, only 2023 is within 3 years of 2025
            self.assertEqual(len(r["uncited_runs"]), 1)  # three uncited sentences in Introduction
            self.assertTrue(r["duplicate_titles"])
            self.assertIn({"key": "gamma2019", "missing": ["journal"]}, r["entries_missing_fields"])
            self.assertEqual([s["section"] for s in r["per_section"]], ["Introduction", "Taxonomy"])
            out = subprocess.run([sys.executable, str(SCRIPTS / "survey_check.py"), "--project-dir", d, "--as-of", "2025"],
                                 capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(out.returncode, 0)
            self.assertIn("cited but not in bib (1): missing2020", out.stdout)

    def test_bad_dir(self):
        with tempfile.TemporaryDirectory() as d:
            out = subprocess.run([sys.executable, str(SCRIPTS / "survey_check.py"), "--project-dir", d],
                                 capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(out.returncode, 2)


class Scaffold(unittest.TestCase):
    def run_cli(self, *a):
        return subprocess.run([sys.executable, str(SCRIPTS / "survey_scaffold.py"), *a],
                              capture_output=True, text=True, encoding="utf-8")

    def test_gate_and_validate(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_cli("init", "--topic", "graph learning", "--out", d).returncode, 0)
            again = self.run_cli("init", "--topic", "graph learning", "--out", d)
            self.assertIn("skipped (exists)", again.stdout)
            blocked = self.run_cli("issues", "--out", d)
            self.assertEqual(blocked.returncode, 1)
            self.assertFalse((Path(d) / "issues.csv").exists())
            plan = Path(d) / "plan.md"
            plan.write_text(plan.read_text(encoding="utf-8").replace("- [ ] Author confirmed", "- [x] Author confirmed"), encoding="utf-8")
            self.assertEqual(self.run_cli("issues", "--out", d, "--sections", "Intro,Taxonomy").returncode, 0)
            self.assertEqual(self.run_cli("validate", str(Path(d) / "issues.csv")).returncode, 0)
            with (Path(d) / "issues.csv").open(encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
            rows[1][7] = "SKIP"  # SKIP without a note is invalid
            with (Path(d) / "issues.csv").open("w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows(rows)
            self.assertEqual(self.run_cli("validate", str(Path(d) / "issues.csv")).returncode, 1)


if __name__ == "__main__":
    unittest.main()
