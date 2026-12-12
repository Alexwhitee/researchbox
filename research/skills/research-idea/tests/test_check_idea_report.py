"""Tests for check_idea_report.py. Run: python -I tests/test_check_idea_report.py"""
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import check_idea_report as c  # noqa: E402

GOOD = (SKILL / "assets" / "example-report-recommended.md").read_text(encoding="utf-8")


class ReportChecks(unittest.TestCase):
    def errs(self, text):
        return c.check(text)[0]

    def test_example_passes(self):
        self.assertEqual(self.errs(GOOD), [])

    def test_eligible_needs_all_gates(self):
        ready = (GOOD.replace("review: self-review", "review: complete")
                 .replace("claim_eligible: false", "claim_eligible: true")
                 .replace("evidence_sufficient: false", "evidence_sufficient: true"))
        self.assertEqual(self.errs(ready), [])
        for key in c.BOOL_KEYS[:-1]:
            self.assertTrue(self.errs(ready.replace(key + ": true", key + ": false")))
        for key in c.STATUS_KEYS:
            self.assertTrue(self.errs(ready.replace(key + ": complete", key + ": incomplete")))
        self.assertTrue(self.errs(ready.replace("部分研究但关键缺口存在", "未定")))

    def test_reference_identity(self):
        for before, after in (("[1](#ref-1)", "[9](#ref-1)"), ("</a>[2]", "</a>[7]"),
                              ("R2: 2", "R2: 1"), ("R2: 2", "R3: 1\n  R2: 2"),
                              ("R2: 2", "R1: 2\n  R2: 2")):
            self.assertTrue(self.errs(GOOD.replace(before, after)))

    def test_missing_frontmatter(self):
        self.assertIn("missing YAML frontmatter", self.errs("# x\n"))

    def test_missing_section(self):
        bad = GOOD.replace("## 查新摘要", "## 其他")
        self.assertTrue(any("查新摘要" in e for e in self.errs(bad)))

    def test_candidate_field_missing(self):
        bad = GOOD.replace("**反证路径**：", "**别的**：")
        self.assertTrue(any("反证路径" in e for e in self.errs(bad)))

    def test_no_falsifiability_wording(self):
        bad = GOOD.replace("可证伪", "可检验").replace("推翻", "否定").replace("反证", "反例")
        self.assertTrue(any("falsifiability" in e for e in self.errs(bad)))

    def test_dangling_citation(self):
        bad = GOOD.replace("[1](#ref-1)，[2](#ref-2)；由规模", "[1](#ref-1)，[3](#ref-3)；由规模")
        self.assertTrue(any("ref-3" in e for e in self.errs(bad)))

    def test_references_must_be_last(self):
        bad = GOOD + "\n## 附录\n\n内容\n"
        self.assertTrue(any("last second-level section" in e for e in self.errs(bad)))

    def test_self_review_cannot_claim(self):
        bad = GOOD.replace("claim_eligible: false", "claim_eligible: true")
        self.assertTrue(any("self-review" in e for e in self.errs(bad)))

    def test_leaked_internal_path(self):
        bad = GOOD.replace("去重后阅读 38 条摘要", "见 .bensz-api/task-1/ 下的记录")
        self.assertTrue(any("leaks" in e for e in self.errs(bad)))

    def test_outcome_section_mismatch(self):
        bad = GOOD.replace("outcome: recommended", "outcome: insufficient")
        self.assertTrue(any("证据缺口与恢复位置" in e for e in self.errs(bad)))

    def test_unreadable_file_exit_code(self):
        r = subprocess.run([sys.executable, "-I", str(SKILL / "scripts" / "check_idea_report.py"), "no-such-file.md"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_good_report_exit_code_zero(self):
        r = subprocess.run([sys.executable, "-I", str(SKILL / "scripts" / "check_idea_report.py"),
                            str(SKILL / "assets" / "example-report-recommended.md")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
