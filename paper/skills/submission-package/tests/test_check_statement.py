import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "check_statement.py"
ASSETS = HERE.parent / "assets"


def run(kind, text=None, path=None, *extra):
    with tempfile.TemporaryDirectory() as d:
        if path is None:
            path = Path(d) / "s.md"
            path.write_text(text, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--kind", kind, *extra, str(path)],
                           capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


class Tests(unittest.TestCase):
    def test_raw_templates_fail(self):
        for kind, name in [("disclosure", "disclosure-statement.md"), ("credit", "credit-statement.md"),
                           ("funding", "funding-statement.md"), ("availability", "availability-ethics.md"),
                           ("cover-letter", "cover-letter.md")]:
            code, out = run(kind, path=ASSETS / name)
            self.assertEqual(code, 1, f"{name}: {out}")
            self.assertIn("ERROR", out)

    def test_disclosure_ok(self):
        t = ("The authors used Tool A (Provider B, version 3) to correct grammar in the Introduction. "
             "The authors reviewed the output and take full responsibility for the content.")
        code, out = run("disclosure", t)
        self.assertEqual(code, 0, out)

    def test_disclosure_leftover_slot(self):
        code, out = run("disclosure", "The authors used {tool} for editing. They take responsibility.")
        self.assertEqual(code, 1)
        self.assertIn("unfilled", out)

    def test_credit_unknown_role_and_ok(self):
        code, out = run("credit", "Author Contributions:\nA. Lee: Conceptualization, Software, Coding.\n")
        self.assertEqual(code, 1)
        self.assertIn("Coding", out)
        code, out = run("credit", "Author Contributions:\nA. Lee: Conceptualization, Writing – original draft.\n"
                                  "B. Wu: Writing - review & editing, Software.\n")
        self.assertEqual(code, 0, out)

    def test_funding(self):
        code, out = run("funding", "Funding: This research received no specific grant from any funding agency.\n"
                                   "Declaration of interest: The authors declare no competing interests.")
        self.assertEqual(code, 0, out)
        code, out = run("funding", "Funding: Thanks to everyone.")
        self.assertEqual(code, 1)

    def test_availability_promise_warns_and_strict_fails(self):
        t = "Code availability: The code will be released after acceptance."
        code, out = run("availability", t)
        self.assertEqual(code, 0)
        self.assertIn("WARNING", out)
        code, _ = run("availability", t, None, "--strict")
        self.assertEqual(code, 1)

    def test_cover_letter(self):
        t = ('Dear Editor,\nWe submit our manuscript "A Study of Things" as a research article. '
             'It has not been published and is not under consideration elsewhere.\nSincerely,\nA. Lee')
        code, out = run("cover-letter", t)
        self.assertEqual(code, 0, out)

    def test_missing_file(self):
        code, _ = run("generic", path=HERE / "nope.md")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
