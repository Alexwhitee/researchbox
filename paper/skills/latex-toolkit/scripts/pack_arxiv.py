#!/usr/bin/env python3
"""Preflight and package a LaTeX project for arXiv upload. Standard library only.

  python pack_arxiv.py --project-dir DIR              preflight report only
  python pack_arxiv.py --project-dir DIR --out X.zip  preflight, then write the archive if no blockers

The archive contains only files the main document actually pulls in (\\input, \\include,
\\includegraphics, \\bibliography, local .sty/.cls/.bst) plus the compiled .bbl when the
project uses BibTeX or biber. It does not flatten \\input commands; arXiv resolves them.
Exit 0 ok (warnings allowed), 1 blockers found, 2 cannot run.
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compile_paper import find_main_tex, strip_comments  # noqa: E402

GFX_EXT = [".pdf", ".png", ".jpg", ".jpeg", ".eps", ".svg"]
ARXIV_BAD_EXT = {".svg", ".gif", ".bmp", ".tif", ".tiff", ".webp"}
SIZE_WARN_MB = 25.0
SIZE_LIMIT_MB = 50.0  # arXiv documents a 50 MB limit; re-check the current limit before upload


def resolve(base: Path, name: str, exts: list[str]) -> Path | None:
    for e in [""] + exts:
        p = base / (name + e)
        if p.is_file():
            return p
    return None


def collect(main: Path) -> tuple[set[Path], list[str], list[str]]:
    base = main.parent
    files: set[Path] = {main}
    blockers: list[str] = []
    warnings: list[str] = []
    queue = [main]
    seen: set[Path] = set()
    while queue:
        cur = queue.pop()
        if cur in seen:
            continue
        seen.add(cur)
        text = strip_comments(cur.read_text(encoding="utf-8", errors="replace"))
        for name in re.findall(r"\\(?:input|include|subfile)\s*\{([^}]*)\}", text):
            p = resolve(base, name.strip(), [".tex"])
            if p:
                files.add(p)
                queue.append(p)
            else:
                blockers.append(f"missing \\input file: {name}")
        for name in re.findall(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", text):
            p = resolve(base, name.strip(), GFX_EXT)
            if p:
                files.add(p)
                if p.suffix.lower() in ARXIV_BAD_EXT:
                    blockers.append(f"graphics format not accepted by pdfLaTeX on arXiv: {p.name}")
            else:
                blockers.append(f"missing figure: {name}")
        for grp in re.findall(r"\\bibliography\s*\{([^}]*)\}", text):
            for b in grp.split(","):
                p = resolve(base, b.strip(), [".bib"])
                if p is None:
                    warnings.append(f"bibliography file {b.strip()}.bib not found (ok only if .bbl is shipped)")
        for grp in re.findall(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", text):
            for pkg in grp.split(","):
                p = resolve(base, pkg.strip(), [".sty"])
                if p:
                    files.add(p)
        for cls in re.findall(r"\\documentclass\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", text):
            p = resolve(base, cls.strip(), [".cls"])
            if p:
                files.add(p)
        for st in re.findall(r"\\bibliographystyle\s*\{([^}]*)\}", text):
            p = resolve(base, st.strip(), [".bst"])
            if p:
                files.add(p)
    return files, blockers, warnings


def preflight(project: Path, main_name: str | None) -> tuple[Path | None, set[Path], list[str], list[str]]:
    main = find_main_tex(project, main_name)
    if main is None:
        return None, set(), ["no main .tex file found"], []
    files, blockers, warnings = collect(main)
    base = main.parent
    bbl = base / f"{main.stem}.bbl"
    text = strip_comments(main.read_text(encoding="utf-8", errors="replace"))
    uses_bib = "\\bibliography{" in text or "\\addbibresource" in text
    if uses_bib:
        if bbl.is_file():
            files.add(bbl)
        else:
            blockers.append(f"{bbl.name} missing: compile once and ship the generated .bbl (arXiv does not run biber)")
    if "\\addbibresource" in text and bbl.is_file():
        warnings.append("biblatex project: confirm the .bbl was produced by the same biblatex version arXiv runs")
    for f in sorted(files):
        raw = f.read_text(encoding="utf-8", errors="replace") if f.suffix in (".tex", ".sty", ".cls") else ""
        if f.suffix == ".tex" and re.search(r"(?m)^\s*%.*\b(TODO|FIXME|XXX)\b", raw):
            warnings.append(f"{f.name}: TODO/FIXME in comments (comments are public on arXiv source)")
        if f.suffix == ".tex" and re.search(r"\\(?:todo|hl|red|lgl|revision)\s*\{", raw):
            warnings.append(f"{f.name}: revision/todo macros present; check they are disabled")
    for p in base.rglob("*"):
        if p.is_file() and p.suffix in (".pdf", ".png") and p not in files and p.parent == base / "figures":
            warnings.append(f"unreferenced figure will be left out: {p.name}")
    total = sum(f.stat().st_size for f in files) / 1e6
    if total > SIZE_LIMIT_MB:
        blockers.append(f"source is {total:.1f} MB, above the {SIZE_LIMIT_MB:.0f} MB limit; compress or rasterize large figures")
    elif total > SIZE_WARN_MB:
        warnings.append(f"source is {total:.1f} MB; consider downsampling figures")
    for f in files:
        if f.name.startswith(".") or f.suffix in (".aux", ".log", ".out", ".synctex.gz", ".fls", ".fdb_latexmk"):
            warnings.append(f"build artifact in file set: {f.name}")
        if " " in f.name:
            warnings.append(f"space in file name: {f.name}")
    return main, files, blockers, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project-dir", default=".")
    ap.add_argument("--main")
    ap.add_argument("--out", help="write this .zip if there are no blockers")
    args = ap.parse_args()
    project = Path(args.project_dir).resolve()
    main_tex, files, blockers, warnings = preflight(project, args.main)
    if main_tex is None:
        print("error: " + blockers[0], file=sys.stderr)
        return 2
    base = main_tex.parent
    print(f"main: {main_tex.name}; {len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.2f} MB")
    for b in blockers:
        print(f"BLOCKER: {b}")
    for w in warnings:
        print(f"warning: {w}")
    if blockers:
        print("RESULT: blockers found; no archive written")
        return 1
    if args.out:
        out = Path(args.out).resolve()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(files):
                z.write(f, f.relative_to(base).as_posix())
        print(f"wrote {out} ({len(files)} files)")
    print("RESULT: ok" + (" (preflight only; pass --out to write the archive)" if not args.out else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
