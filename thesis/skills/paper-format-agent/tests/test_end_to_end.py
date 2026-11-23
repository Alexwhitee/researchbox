"""End to end through the shipped entry point scripts/run.py on a synthetic paper."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from docx import Document

SKILL = Path(__file__).resolve().parents[1]
GUIDE = (SKILL / "assets" / "synthetic_format_guide.md").read_text(encoding="utf-8")


class EndToEndTests(unittest.TestCase):
    def test_run_py_formats_and_content_guard_reports_unchanged(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            paper = td / "paper.docx"
            doc = Document()
            for text in ["摘要", "这是一段用于测试的摘要内容。", "关键词：测试；格式", "第一章 绪论", "这是正文第一段，用于检查字体和行距。", "图 1-1 测试图"]:
                doc.add_paragraph(text)
            doc.save(paper)
            guide = td / "guide.txt"
            guide.write_text(GUIDE, encoding="utf-8")
            out = td / "out"
            cp = subprocess.run(
                [sys.executable, "-I", str(SKILL / "scripts" / "run.py"), "--format-file", str(guide),
                 "--paper-file", str(paper), "--out-dir", str(out), "--engine", "python"],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(cp.returncode, 0, cp.stderr)
            report = json.loads((out / "format_report.json").read_text(encoding="utf-8"))
            self.assertFalse(report["content_changed"])
            self.assertTrue(report["content_guard_enforced"])
            self.assertEqual(report["content_fingerprint_before"], report["content_fingerprint_after"])
            self.assertTrue((out / "formatted_paper_v3.docx").exists())
            before = [p.text for p in Document(paper).paragraphs]
            after = [p.text for p in Document(out / "formatted_paper_v3.docx").paragraphs]
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
