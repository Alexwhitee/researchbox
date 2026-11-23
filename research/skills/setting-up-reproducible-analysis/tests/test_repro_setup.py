import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "repro_setup.py"


def run(*args):
    cp = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout, cp.stderr


class ReproTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.raw = Path(self.td.name) / "raw"
        (self.raw / "sub").mkdir(parents=True)
        (self.raw / "a.csv").write_text("x\n1\n", encoding="utf-8")
        (self.raw / "sub" / "b.csv").write_text("y\n2\n", encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def test_checksum_write_and_verify_ok(self):
        self.assertEqual(run("checksum", self.raw)[0], 0)
        text = (self.raw / "CHECKSUMS.sha256").read_text(encoding="utf-8")
        self.assertIn("  a.csv", text)
        self.assertIn("  sub/b.csv", text)
        code, out, _ = run("checksum", self.raw, "--verify")
        self.assertEqual(code, 0, out)
        self.assertIn("2 file(s) unchanged", out)

    def test_verify_detects_change_add_remove(self):
        run("checksum", self.raw)
        (self.raw / "a.csv").write_text("x\n999\n", encoding="utf-8")
        (self.raw / "c.csv").write_text("z\n", encoding="utf-8")
        (self.raw / "sub" / "b.csv").unlink()
        code, out, _ = run("checksum", self.raw, "--verify")
        self.assertEqual(code, 1)
        self.assertIn("CHANGED  a.csv", out)
        self.assertIn("ADDED    c.csv", out)
        self.assertIn("REMOVED  sub/b.csv", out)

    def test_verify_without_record_and_missing_dir(self):
        self.assertEqual(run("checksum", self.raw, "--verify")[0], 2)
        self.assertEqual(run("checksum", self.raw / "nope")[0], 2)

    def test_env_and_seed_snippet(self):
        code, out, _ = run("env")
        self.assertEqual(code, 0)
        self.assertIn("python:", out)
        code, out, _ = run("seed-snippet", "--seed", "7")
        self.assertEqual(code, 0)
        self.assertIn("SEED = 7", out)
        compile(out, "<snippet>", "exec")  # must be valid Python


if __name__ == "__main__":
    unittest.main()
