"""End-to-end tests on the minimal example (run: python -I tests/test_defense_pptx.py).

Needs python-pptx and Pillow. Copies the skill to a temp dir so nothing is written into it.
PowerPoint COM scripts (*.ps1) are not covered here; the example falls back to a placeholder preview.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def run(cwd_skill: Path, script: str, *args):
    cp = subprocess.run([sys.executable, "-I", str(cwd_skill / "scripts" / script), *args],
                        capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout + cp.stderr


class DefenseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.skill = cls.tmp / "defense-pptx"
        shutil.copytree(SKILL, cls.skill, ignore=shutil.ignore_patterns("__pycache__"))
        ex = cls.skill / "examples" / "minimal_markdown"
        cp = subprocess.run([sys.executable, "-I", str(ex / "run_example.py")], capture_output=True, text=True, encoding="utf-8")
        assert cp.returncode == 0, cp.stdout + cp.stderr
        cls.ex = ex
        cls.deck = ex / "final.pptx"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_deck_built_and_scanned(self):
        self.assertTrue(self.deck.is_file())
        code, out = run(self.skill, "scan_pptx_text.py", "--pptx", str(self.deck), "--bad", "TODO,占位")
        self.assertEqual(code, 0, out)

    def test_trace_clean_on_example_and_flags_edit(self):
        thesis = self.ex / "thesis.md"
        code, out = run(self.skill, "check_trace.py", "--slides", str(self.deck), "--source", str(thesis))
        self.assertEqual(code, 0, out)
        from pptx import Presentation
        prs = Presentation(str(self.deck))
        for sh in prs.slides[3].shapes:
            if getattr(sh, "has_text_frame", False) and "4 页" in sh.text_frame.text:
                for par in sh.text_frame.paragraphs:
                    for r in par.runs:
                        r.text = r.text.replace("4 页", "47 页")
        edited = self.tmp / "edited.pptx"
        prs.save(str(edited))
        code, out = run(self.skill, "check_trace.py", "--slides", str(edited), "--source", str(thesis), "--json")
        self.assertEqual(code, 1, out)
        self.assertIn("47", {f["item"] for f in json.loads(out[out.index("{"):])["findings"]})

    def test_overflow_estimate(self):
        code, out = run(self.skill, "estimate_overflow.py", "--pptx", str(self.deck))
        self.assertEqual(code, 0, out)
        from pptx import Presentation
        from pptx.util import Inches, Pt
        prs = Presentation()
        s = prs.slides.add_slide(prs.slide_layouts[6])
        tb = s.shapes.add_textbox(Inches(1), Inches(1), Inches(3), Inches(0.6))
        tb.text_frame.text = "很长的中文文本用来触发溢出。" * 6
        tb.text_frame.paragraphs[0].runs[0].font.size = Pt(20)
        bad = self.tmp / "over.pptx"
        prs.save(str(bad))
        code, out = run(self.skill, "estimate_overflow.py", "--pptx", str(bad))
        self.assertEqual(code, 1)
        self.assertIn("TEXT_OVERFLOW", out)


if __name__ == "__main__":
    unittest.main()
