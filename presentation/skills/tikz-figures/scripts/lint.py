#!/usr/bin/env python3
"""One static-check entry point for a TikZ figure .tex (Python port of the original lint.sh).

  python lint.py figure.tex [--no-compile] [--engine xelatex|pdflatex|lualatex]

Pipeline:
  1. tikz-validator.py       static: micro-slope / overflow / collision / direction (always runs)
  2. LaTeX compile            must compile (skipped with --no-compile or when no engine is installed)
  3. missing-character gate   xelatex fails SILENTLY on unresolved fonts: "Missing character" must be 0
  4. pdf-overlap-checker.py   post-compile geometry; needs PyMuPDF (pip install pymupdf)
  5. tikz-design-linter.py    advisory density metrics, never blocks

Exit code: 0 clean (no HARD issue), 1 HARD issue found, 2 setup error.
When no TeX engine is installed the script runs step 1 and 5 only, says so, and exits 0 or 1
from the static result alone: that is NOT a compile verification.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARD = {"text-overlap", "text-overflow", "off-center", "text-line", "node-overlap", "line-crossing"}


def run(cmd, cwd, timeout=300):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout, env=env)


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tex", help="figure .tex file")
    ap.add_argument("--no-compile", action="store_true", help="static checks only")
    ap.add_argument("--engine", default="xelatex", choices=["xelatex", "pdflatex", "lualatex"])
    a = ap.parse_args()

    tex = Path(a.tex).resolve()
    if not tex.is_file():
        print(f"no such file: {tex}")
        return 2
    base, cwd = tex.stem, tex.parent
    hard = False

    print("-- 1. pre-compile static lint (tikz-validator) --")
    r = run([sys.executable, str(HERE / "tikz-validator.py"), tex.name], cwd)
    print(r.stdout.rstrip() or "(no output)")
    if r.stderr.strip():
        print(r.stderr.rstrip())
    if r.returncode == 2:
        print("   ^ ERROR class: fix before compiling")
        hard = True

    engine = shutil.which(a.engine)
    compiled = False
    if a.no_compile:
        print("-- 2-4. compile and PDF checks skipped (--no-compile) --")
    elif not engine:
        print(f"-- 2-4. SKIPPED: '{a.engine}' not found on PATH. Install TeX Live/MiKTeX to verify compilation. --")
    else:
        print(f"-- 2. compile ({a.engine}) --")
        c = run([engine, "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd)
        if c.returncode != 0:
            print("   !! COMPILE FAILED:")
            for ln in [l for l in c.stdout.splitlines() if l.startswith("! ")][:3]:
                print("     " + ln)
            return 1
        compiled = True
        print("   compile OK")

        print("-- 3. missing-character gate --")
        log = cwd / f"{base}.log"
        n = 0
        if log.exists():
            lines = [l for l in log.read_text(encoding="utf-8", errors="replace").splitlines() if "Missing character" in l]
            n = len(lines)
            if n:
                print(f"   !! {n} Missing-character lines: a font (often CJK) is not resolving")
                for l in lines[:3]:
                    print("     " + l)
                hard = True
        if not n:
            print("   0 missing characters")

        print("-- 4. post-compile geometry (pdf-overlap-checker) --")
        pdf = cwd / f"{base}.pdf"
        o = run([sys.executable, str(HERE / "pdf-overlap-checker.py"), pdf.name, "--json"], cwd)
        try:
            errs = json.loads(o.stdout).get("errors", [])
            cnt = Counter(e.get("category") for e in errs)
            h = {k: v for k, v in cnt.items() if k in HARD}
            cand = {k: v for k, v in cnt.items() if k not in HARD}
            print(f"   HARD {sum(h.values())} | {h or '{}'}")
            print(f"   CAND {sum(cand.values())} | {cand or '{}'} (line-through-node / node-overlap are often false "
                  "positives on heatmaps, matrices and fan-in: triage against the rendered PNG)")
            hard = hard or bool(h)
        except (json.JSONDecodeError, AttributeError):
            print("   overlap checker produced no JSON (is PyMuPDF installed? pip install pymupdf):")
            print("   " + (o.stderr.strip().splitlines() or ["(no stderr)"])[-1])

    print("-- 5. design density (advisory, never blocks) --")
    d = run([sys.executable, str(HERE / "tikz-design-linter.py"), tex.name], cwd)
    for ln in d.stdout.rstrip().splitlines()[-6:]:
        print("   " + ln)

    print("-" * 60)
    if hard:
        print("HARD issues above: fix, then re-run.")
        return 1
    note = "" if compiled else " (static only: compilation NOT verified)"
    print(f"CLEAN: no HARD issues{note}. Still look at the rendered figure: checkers are a floor, not a ceiling.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
