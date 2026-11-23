#!/usr/bin/env python3
"""Export a .drawio file to a preview PNG through the draw.io desktop CLI. Degrades gracefully.

  python export_preview.py figure.drawio [--out-dir preview] [--dpi 300]

Route used (more reliable than direct PNG export in some environments):
  drawio -x -f pdf -o out.pdf figure.drawio   then   pdftoppm -png -r DPI out.pdf preview

If the draw.io CLI (command `drawio`, or draw.io.exe on Windows) or pdftoppm is missing, the script
says exactly what is missing and exits 2 WITHOUT producing a preview. A figure that was never
exported has not been visually verified: report that to the user instead of claiming it looks fine.
Nothing is uploaded; export runs locally.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_drawio() -> str | None:
    for name in ("drawio", "draw.io", "draw.io.exe"):
        p = shutil.which(name)
        if p:
            return p
    candidates = [
        os.path.join(os.environ.get("ProgramFiles", ""), "draw.io", "draw.io.exe"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "draw.io", "draw.io.exe"),
        "/Applications/draw.io.app/Contents/MacOS/draw.io",
    ]
    return next((c for c in candidates if c and os.path.isfile(c)), None)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out-dir", default=None, help="default: next to the .drawio file")
    ap.add_argument("--dpi", type=int, default=300)
    a = ap.parse_args()

    src = Path(a.file).resolve()
    if not src.is_file():
        print(f"no such file: {src}")
        return 2
    cli, ppm = find_drawio(), shutil.which("pdftoppm")
    missing = []
    if not cli:
        missing.append("the draw.io desktop CLI (install draw.io desktop; command `drawio`)")
    if not ppm:
        missing.append("pdftoppm (poppler)")
    if missing:
        print("Cannot export a preview: missing " + " and ".join(missing) + ".")
        print("Tell the user the figure is NOT visually verified; the .drawio file can still be opened in "
              "app.diagrams.net. Run scripts/validate_drawio.py for the structural checks.")
        return 2

    out = Path(a.out_dir).resolve() if a.out_dir else src.parent
    out.mkdir(parents=True, exist_ok=True)
    pdf = out / f"{src.stem}.pdf"
    r = subprocess.run([cli, "-x", "-f", "pdf", "-o", str(pdf), str(src)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=180)
    if r.returncode != 0 or not pdf.is_file():
        print("draw.io export failed:", (r.stderr or r.stdout).strip()[-400:])
        return 1
    prefix = out / f"{src.stem}-preview"
    r = subprocess.run([ppm, "-png", "-r", str(a.dpi), str(pdf), str(prefix)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=180)
    if r.returncode != 0:
        print("pdftoppm failed:", r.stderr.strip()[-400:])
        return 1
    for p in sorted(out.glob(f"{src.stem}-preview*.png")):
        print("wrote", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
