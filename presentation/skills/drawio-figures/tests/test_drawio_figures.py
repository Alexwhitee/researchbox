"""Offline tests for drawio-figures. Run: python -I tests/test_drawio_figures.py
The draw.io CLI is not required (and its export is NOT covered: no draw.io app is assumed)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
V = SKILL / "scripts" / "validate_drawio.py"
E = SKILL / "scripts" / "export_preview.py"
GOOD = SKILL / "assets" / "examples" / "minimal-roadmap.drawio"
BAD = SKILL / "assets" / "examples" / "broken-sample.drawio"


def run(*args):
    return subprocess.run([sys.executable, "-I", *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def wrap(cells: str) -> str:
    return ('<mxfile><diagram name="t"><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            + cells + "</root></mxGraphModel></diagram></mxfile>")


class Validator(unittest.TestCase):
    def check(self, xml, *extra):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.drawio"
            f.write_text(xml, encoding="utf-8")
            return run(V, f, *extra)

    def test_help(self):
        self.assertEqual(run(V, "--help").returncode, 0)
        self.assertEqual(run(E, "--help").returncode, 0)

    def test_good_sample_passes_strict(self):
        r = run(V, GOOD, "--strict")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 error(s), 0 warning(s)", r.stdout)

    def test_bad_sample_reports_planted_defects(self):
        r = run(V, BAD)
        self.assertEqual(r.returncode, 1)
        for needle in ("duplicate id", "does not exist", "fontSize 9", "defined after edges", "slanted"):
            self.assertIn(needle, r.stdout)

    def test_json_output(self):
        r = run(V, BAD, "--json")
        data = json.loads(r.stdout)
        self.assertTrue(data["errors"] and data["warnings"])

    def test_malformed_xml_exit_2(self):
        r = self.check("<mxfile><diagram>")
        self.assertEqual(r.returncode, 2)
        self.assertIn("not well-formed", r.stdout)

    def test_wrong_root_exit_2(self):
        self.assertEqual(self.check("<svg/>").returncode, 2)

    def test_missing_file_exit_2(self):
        self.assertEqual(run(V, "nope.drawio").returncode, 2)

    def test_compressed_diagram_is_reported(self):
        r = self.check('<mxfile><diagram name="c">jZJBb4MwDIV/DfcKkBb1PHq</diagram></mxfile>')
        self.assertEqual(r.returncode, 1)
        self.assertIn("compressed", r.stdout)

    def test_dangling_parent(self):
        r = self.check(wrap('<mxCell id="v" value="x" style="rounded=1;" vertex="1" parent="zzz">'
                            '<mxGeometry x="0" y="0" width="100" height="40" as="geometry"/></mxCell>'))
        self.assertEqual(r.returncode, 1)
        self.assertIn("parent 'zzz' does not exist", r.stdout)

    def test_zero_size_vertex(self):
        r = self.check(wrap('<mxCell id="v" value="x" vertex="1" parent="1">'
                            '<mxGeometry x="0" y="0" width="0" height="40" as="geometry"/></mxCell>'))
        self.assertEqual(r.returncode, 1)

    def test_container_child_is_not_an_overlap(self):
        cells = ('<mxCell id="p" value="" style="rounded=1;fillColor=#EEEEEE;" vertex="1" parent="1">'
                 '<mxGeometry x="0" y="0" width="400" height="300" as="geometry"/></mxCell>'
                 '<mxCell id="c" value="child" style="rounded=1;fontSize=14;" vertex="1" parent="1">'
                 '<mxGeometry x="20" y="20" width="200" height="60" as="geometry"/></mxCell>')
        r = self.check(wrap(cells), "--strict")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_cjk_label_width(self):
        cells = ('<mxCell id="c" value="一二三四五六七八九十" style="rounded=1;fontSize=12;" vertex="1" parent="1">'
                 '<mxGeometry x="0" y="0" width="80" height="40" as="geometry"/></mxCell>')
        r = self.check(wrap(cells))
        self.assertIn("needed for its label", r.stdout)


class Export(unittest.TestCase):
    def test_export_degrades_without_cli(self):
        import shutil
        if shutil.which("drawio") or shutil.which("pdftoppm"):
            self.skipTest("draw.io CLI or pdftoppm present: degradation path not exercised here")
        r = run(E, GOOD)
        self.assertEqual(r.returncode, 2)
        self.assertIn("NOT visually verified", r.stdout)

    def test_export_missing_file(self):
        self.assertEqual(run(E, "nope.drawio").returncode, 2)


if __name__ == "__main__":
    unittest.main()
