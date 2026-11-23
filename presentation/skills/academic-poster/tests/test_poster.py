"""Tests for poster_budget.py and build_poster_pptx.py (run: python -I tests/test_poster.py).

Needs python-pptx and Pillow for the build tests.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
EX = SKILL / "assets" / "example"


def run(script, *args):
    cp = subprocess.run([sys.executable, "-I", str(SKILL / "scripts" / script), *args], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout, cp.stderr


class PosterTests(unittest.TestCase):
    def test_budget_ok_on_example(self):
        code, out, _ = run("poster_budget.py", "--copy", str(EX / "poster-copy.md"))
        self.assertEqual(code, 0, out)

    def test_budget_flags_overlong_poster(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "c.md"
            long_bullet = " ".join(["word"] * 40)
            p.write_text("# T\n" + "".join(f"## S{i}\n- {long_bullet}\n- {long_bullet}\n" for i in range(9)), encoding="utf-8")
            code, out, _ = run("poster_budget.py", "--copy", str(p), "--json")
            self.assertEqual(code, 1)
            items = " ".join(json.loads(out)["items"])
            self.assertIn("sections", items)
            self.assertIn("bullet", items)
            self.assertIn("Takeaway", items)
            self.assertIn("figure", items)

    def test_build_poster_with_placeholder_and_figure(self):
        try:
            from pptx import Presentation
        except ImportError:
            self.skipTest("python-pptx not installed")
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "p.pptx"
            code, stdout, err = run("build_poster_pptx.py", "--spec", str(EX / "poster.json"), "--out", str(out))
            self.assertEqual(code, 0, err)
            info = json.loads(stdout)
            self.assertEqual(info["placeholders"], 1)  # missing figure is a visible placeholder, not invented
            prs = Presentation(str(out))
            texts = "\n".join(sh.text_frame.text for sh in prs.slides[0].shapes if sh.has_text_frame)
            self.assertIn("PLACEHOLDER", texts)
            self.assertIn("87.5%", texts)
            self.assertEqual(sum(1 for sh in prs.slides[0].shapes if sh.shape_type == 13), 1)  # the one real picture
            self.assertAlmostEqual(prs.slide_width / 914400, 23.4, delta=0.1)

    def test_fit_warning_when_text_too_long(self):
        try:
            import pptx  # noqa: F401
        except ImportError:
            self.skipTest("python-pptx not installed")
        with tempfile.TemporaryDirectory() as td:
            spec = {"title": "T", "size": "A2-portrait", "columns": 2,
                    "sections": [{"heading": "H", "bullets": ["很长的一句话用来撑满版面。" * 30] * 12}]}
            sp = Path(td) / "s.json"
            sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
            code, _, err = run("build_poster_pptx.py", "--spec", str(sp), "--out", str(Path(td) / "o.pptx"))
            self.assertEqual(code, 1)
            self.assertIn("FIT WARNING", err)


if __name__ == "__main__":
    unittest.main()
