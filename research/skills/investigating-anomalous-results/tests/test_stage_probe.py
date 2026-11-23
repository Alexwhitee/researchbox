import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "stage_probe.py"


def run(*args):
    cp = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout, cp.stderr


class StageProbeTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.d = Path(self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def w(self, name, text):
        p = self.d / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_single_file_profile(self):
        p = self.w("raw.csv", "id,x,label\n1,0.5,a\n2,,b\n3,1.5,a\n")
        code, out, _ = run(p)
        self.assertEqual(code, 0)
        self.assertIn("3 rows", out)
        self.assertIn("x: n=2 null=1 min=0.5 mean=1 max=1.5", out)
        self.assertIn("label: n=3 null=0 distinct=2", out)

    def test_stage_comparison_flags_unit_blowup(self):
        raw = self.w("raw.csv", "x\n1\n2\n3\n")
        derived = self.w("derived.csv", "x\n10000000\n20000000\n")
        code, out, _ = run(raw, derived)
        self.assertEqual(code, 0)
        self.assertIn("raw.csv:3  ->  derived.csv:2", out)
        self.assertIn("more than 10x", out)

    def test_utf8_bom_and_chinese(self):
        p = self.d / "z.csv"
        p.write_bytes("﻿编号,值\n1,2\n".encode("utf-8"))
        code, out, _ = run(p)
        self.assertEqual(code, 0)
        self.assertIn("值: n=1", out)

    def test_errors(self):
        self.assertEqual(run(self.d / "nope.csv")[0], 2)
        self.assertEqual(run(self.w("empty.csv", ""))[0], 2)


if __name__ == "__main__":
    unittest.main()
