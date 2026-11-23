"""Tests for the latex-toolkit scripts. Run: python -m unittest discover -s tests (from the skill dir)
or: python tests/test_scripts.py. No TeX install required."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import compile_paper as cp  # noqa: E402
import prose_rhythm as pr  # noqa: E402
import verify_edit as ve  # noqa: E402


def read(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8")


class LogParsing(unittest.TestCase):
    def test_issues_log(self):
        res = cp.parse_log(read("sample_with_issues.log"))
        self.assertEqual([c["key"] for c in res["undefined_citations"]], ["smith2023", "jones2022"])
        self.assertEqual(res["undefined_citations"][0]["line"], 14)
        self.assertEqual(res["undefined_references"][0]["key"], "fig:overview")
        self.assertEqual(res["multiply_defined"], ["sec:method"])
        self.assertEqual(sorted(o["pt"] for o in res["overfull"]), [3.1, 23.4])
        self.assertEqual(res["overfull"][0]["line"], 55)
        self.assertEqual(res["underfull_count"], 1)
        self.assertEqual(res["pages"], 9)
        self.assertEqual(res["missing_files"][0]["file"], "figs/arch.pdf")
        msgs = [e["message"] for e in res["errors"]]
        self.assertTrue(any("Undefined control sequence" in m for m in msgs))
        undefined = [e for e in res["errors"] if "Undefined control sequence" in e["message"]][0]
        self.assertEqual(undefined["line"], 12)
        self.assertTrue(cp.has_issues(res, strict=False))

    def test_clean_log_overfull_only(self):
        res = cp.parse_log(read("sample_clean.log"))
        self.assertEqual(len(res["overfull"]), 1)
        self.assertFalse(cp.has_issues(res, strict=False))
        self.assertTrue(cp.has_issues(res, strict=True))
        self.assertIn("RESULT: clean", cp.format_report(res, strict=False))

    def test_wrapped_line_is_rejoined(self):
        res = cp.parse_log(read("sample_wrapped.log"))
        self.assertEqual(len(res["undefined_citations"]), 1)
        self.assertEqual(res["undefined_citations"][0]["key"], "averyveryverylongcitationkeythatwrapsacrossthelinebreak2024")

    def test_cli_parse_log_exit_codes(self):
        run = lambda f: subprocess.run([sys.executable, str(SCRIPTS / "compile_paper.py"), "--parse-log", str(HERE / f)],
                                       capture_output=True, text=True, encoding="utf-8").returncode
        self.assertEqual(run("sample_with_issues.log"), 1)
        self.assertEqual(run("sample_clean.log"), 0)
        self.assertEqual(run("does_not_exist.log"), 2)


class ProjectInspection(unittest.TestCase):
    def test_inspect_and_no_tex_degrades(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "sections").mkdir()
            (p / "sections" / "intro.tex").write_text("Hello \\includegraphics{figs/a}.\n", encoding="utf-8")
            (p / "ref.bib").write_text("@article{a,title={t}}\n", encoding="utf-8")
            (p / "main.tex").write_text(
                "\\documentclass[11pt]{article}\n\\usepackage{graphicx,amsmath}\n"
                "% \\usepackage{ctex}\n\\begin{document}\n\\input{sections/intro}\\input{sections/gone}\n"
                "\\bibliographystyle{plain}\n\\bibliography{ref,missing}\n\\end{document}\n", encoding="utf-8")
            info = cp.inspect_project(cp.find_main_tex(p))
            self.assertEqual(info["documentclass"], "article")
            self.assertEqual(info["suggested_engine"], "pdflatex")  # commented ctex must not count
            self.assertEqual(info["bibliography"]["style"], "plain")
            self.assertEqual(info["missing_bib_files"], ["missing"])
            self.assertEqual(info["missing_inputs"], ["sections/gone"])
            self.assertEqual(info["missing_graphics"], ["figs/a"])
            # With an empty PATH the compile path must exit 2 with a clear message, not crash.
            r = subprocess.run([sys.executable, str(SCRIPTS / "compile_paper.py"), "--project-dir", d],
                               capture_output=True, text=True, encoding="utf-8", env={"PATH": "", "SYSTEMROOT": "C:\\Windows"})
            self.assertEqual(r.returncode, 2)
            self.assertIn("cannot compile", r.stderr)


class VerifyEdit(unittest.TestCase):
    BASE = ("We use $x^2$ here~\\cite{a,b}. See Fig.~\\ref{fig:one} for 12 runs.\n"
            "\\begin{equation}y=1\\end{equation}\n\\label{sec:x}\n% note\n")

    def test_clean_rewrite_passes(self):
        after = self.BASE.replace("We use", "Here we use").replace("for 12 runs", "for 12 runs of the model")
        self.assertEqual(ve.analyze(self.BASE, after, False), {})

    def test_detects_changes(self):
        cases = {
            "cite_keys": self.BASE.replace("{a,b}", "{a}"),
            "ref_keys": self.BASE.replace("fig:one", "fig:two"),
            "labels": self.BASE.replace("sec:x", "sec:y"),
            "math": self.BASE.replace("x^2", "x^3"),
            "numbers_in_prose": self.BASE.replace("12 runs", "15 runs"),
            "comments": self.BASE.replace("% note", ""),
            "environments": self.BASE.replace("\\begin{equation}y=1\\end{equation}", "y=1"),
        }
        for key, after in cases.items():
            self.assertIn(key, ve.analyze(self.BASE, after, False), key)


class Rhythm(unittest.TestCase):
    def test_flags_fillers_and_monotone(self):
        text = ("In order to test this idea we ran a small study of models. The first model was run on the data set. "
                "The second model was run on the data set. The third model was run on the data set.\n\n"
                "Short one here. It is worth noting that results varied widely across all of the runs we completed today.\n")
        rep = pr.analyze(text)
        self.assertGreaterEqual(rep["fillers"].get("in order to", 0), 1)
        self.assertGreaterEqual(rep["fillers"].get("it is worth noting that", 0), 1)
        self.assertGreaterEqual(len(rep["monotone_sentence_runs"]), 1)


class Packaging(unittest.TestCase):
    def test_blockers_then_archive(self):
        import pack_arxiv as pa
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "main.tex").write_text(
                "\\documentclass{article}\n\\begin{document}\n\\includegraphics{fig}\n"
                "\\bibliographystyle{plain}\\bibliography{ref}\n\\end{document}\n", encoding="utf-8")
            (p / "ref.bib").write_text("@article{a,title={t}}\n", encoding="utf-8")
            _, _, blockers, _ = pa.preflight(p, None)
            self.assertTrue(any("missing figure" in b for b in blockers))
            self.assertTrue(any(".bbl missing" in b for b in blockers))
            (p / "fig.pdf").write_bytes(b"%PDF-1.4")
            (p / "main.bbl").write_text("\\begin{thebibliography}{1}\\end{thebibliography}\n", encoding="utf-8")
            _, files, blockers, _ = pa.preflight(p, None)
            self.assertEqual(blockers, [])
            self.assertEqual({f.name for f in files}, {"main.tex", "fig.pdf", "main.bbl"})


if __name__ == "__main__":
    unittest.main()
