#!/usr/bin/env python3
"""Trace check: do the numbers and equations on slides / a poster come from the paper?

Shared script. Identical copies live in beamer-talk, defense-pptx and academic-poster
(registered in scripts/check_shared_sync.py); edit one and re-sync the others.

Usage:
  python check_trace.py --slides deck.tex   --source thesis.tex [more sources ...]
  python check_trace.py --slides deck.pptx  --source thesis.md
  python check_trace.py --slides poster.md  --source paper.txt --json

--slides  one file: .tex (Beamer or poster), .md/.txt, or .pptx (needs python-pptx)
--source  one or more files with the paper text: .tex, .md, .txt, or .pdf (needs PyMuPDF)

What it reports, per slide/frame:
  NUMBER    a number on the slide that appears nowhere in the sources
  EQUATION  a displayed equation that does not occur (whitespace-insensitive) in the sources
  FIGURE    (.tex only, with --check-figures) an \\includegraphics file that does not exist

It never edits anything. A hit is a question for the author, not a verdict: a number may be
legitimately derived (a sum, a rounding) or the paper text may have been converted badly.
Exit code: 0 nothing to review, 1 items to review, 2 usage or input error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

NUM_RE = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")
# numbers that only label things: 图 3, Table 2, 第 4 章, §2.1, Eq. 5, P7
LABEL_RE = re.compile(
    r"(图|表|第|章|节|页|§|式|公式|Fig\.?|Figure|Table|Tab\.?|Eq\.?|Equation|Section|Sec\.?|Chapter|Slide|P)\s*\(?\d+(?:\.\d+)*",
    re.IGNORECASE,
)
DIM_RE = re.compile(r"-?\d*\.?\d+\s*(?:cm|mm|pt|em|ex|in|bp|px|sp)\b")
FRAC_DIM_RE = re.compile(r"\d*\.?\d+\s*\\(?:textwidth|textheight|linewidth|columnwidth|paperwidth|paperheight|baselineskip)")
LAYOUT_ARG_RE = re.compile(
    r"\\(?:sectiondivider|vskip|vspace|hspace|hskip|fontsize|setlength|usepackage|documentclass|"
    r"definecolor|color|setbeamersize|setbeamertemplate|usetheme|usecolortheme|column|begin\{column\}|"
    r"includegraphics|resizebox|scalebox|rotatebox|tikzset|draw|node|fill|filldraw|path|clip|"
    r"hypersetup|geometry|setcounter|addtocounter|pgfmathsetmacro|thicklines|linewidth|aspectratio)"
    r"(?:\s*\[[^\]]*\])?(?:\s*\{[^}]*\}){0,3}"
)
OPT_ARG_RE = re.compile(r"\[[^\]\n]*\]")
EQ_ENVS = ("equation", "equation*", "align", "align*", "gather", "gather*", "multline", "multline*", "eqnarray", "eqnarray*")


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise SystemExit("error: reading a PDF source needs PyMuPDF (pip install pymupdf); or pass a text/tex/md version")
        with fitz.open(str(path)) as doc:
            return "\n".join(page.get_text() for page in doc)
    return path.read_text(encoding="utf-8", errors="replace")


def strip_tex_comments(text: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", text)


def norm_number(token: str):
    try:
        return Decimal(token).normalize()
    except InvalidOperation:
        return None


def clean_for_numbers(text: str) -> str:
    text = text.replace("\\%", "%").replace("\\,", "").replace("~", " ")
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)  # 1,234 -> 1234
    text = re.sub(r"(?<=\d)\{,\}(?=\d)", "", text)
    return text


def numbers_in(text: str, *, ignore_layout: bool) -> set:
    text = clean_for_numbers(text)
    if ignore_layout:
        text = FRAC_DIM_RE.sub(" ", text)
        text = DIM_RE.sub(" ", text)
        text = LAYOUT_ARG_RE.sub(" ", text)
        text = OPT_ARG_RE.sub(" ", text)
    text = LABEL_RE.sub(" ", text) if ignore_layout else text
    out = set()
    for m in NUM_RE.finditer(text):
        n = norm_number(m.group())
        if n is not None:
            out.add(n)
    return out


def squash(eq: str) -> str:
    eq = re.sub(r"\\(?:label|nonumber|notag)\{?[^}\s]*\}?", "", eq)
    eq = re.sub(r"\\(?:left|right|big|Big|bigg|Bigg)\b", "", eq)
    return re.sub(r"[\s{}]", "", eq)


def equations_in(tex: str) -> list[str]:
    found = []
    for m in re.finditer(r"\\\[(.+?)\\\]", tex, re.S):
        found.append(m.group(1))
    for m in re.finditer(r"\$\$(.+?)\$\$", tex, re.S):
        found.append(m.group(1))
    for env in EQ_ENVS:
        e = re.escape(env)
        for m in re.finditer(rf"\\begin\{{{e}\}}(.+?)\\end\{{{e}\}}", tex, re.S):
            found.append(m.group(1))
    return [f for f in found if squash(f)]


# ---- slide loading -------------------------------------------------------

def split_tex_frames(tex: str) -> list[tuple[str, str]]:
    tex = strip_tex_comments(tex)
    frames = []
    for i, m in enumerate(re.finditer(r"\\begin\{frame\}(.*?)\\end\{frame\}", tex, re.S), 1):
        body = m.group(1)
        title = re.search(r"\\frametitle\{([^}]*)\}", body) or re.search(r"^\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", body)
        label = f"frame {i}" + (f" ({title.group(1).strip()[:40]})" if title else "")
        body = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", body, flags=re.S)
        frames.append((label, body))
    if not frames:  # poster or fragment: treat the whole document as one unit
        body = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", tex, flags=re.S)
        body = body.split("\\begin{document}", 1)[-1]
        frames.append(("document", body))
    return frames


def split_pptx(path: Path) -> list[tuple[str, str]]:
    try:
        from pptx import Presentation
    except ImportError:
        raise SystemExit("error: reading .pptx needs python-pptx (pip install python-pptx)")
    prs = Presentation(str(path))
    out = []
    for i, slide in enumerate(prs.slides, 1):
        parts = []

        def walk(shapes):
            for sh in shapes:
                if sh.shape_type == 6:  # group
                    walk(sh.shapes)
                    continue
                if getattr(sh, "has_text_frame", False) and sh.has_text_frame:
                    parts.append(sh.text_frame.text)
                if getattr(sh, "has_table", False) and sh.has_table:
                    for row in sh.table.rows:
                        for cell in row.cells:
                            parts.append(cell.text)

        walk(slide.shapes)
        if slide.has_notes_slide:
            parts.append(slide.notes_slide.notes_text_frame.text)
        out.append((f"slide {i}", "\n".join(parts)))
    return out


def split_text(text: str) -> list[tuple[str, str]]:
    """Markdown/plain text: one unit per top-level heading, else the whole file."""
    chunks = re.split(r"(?m)^(?=#{1,2}\s)", text)
    chunks = [c for c in chunks if c.strip()]
    if len(chunks) <= 1:
        return [("document", text)]
    out = []
    for i, c in enumerate(chunks, 1):
        head = c.splitlines()[0].lstrip("# ").strip()[:40]
        out.append((f"section {i} ({head})", c))
    return out


def load_units(path: Path) -> list[tuple[str, str, bool]]:
    suffix = path.suffix.lower()
    if suffix == ".pptx":
        return [(n, t, False) for n, t in split_pptx(path)]
    text = read_text(path)
    if suffix == ".tex":
        return [(n, t, True) for n, t in split_tex_frames(text)]
    return [(n, t, False) for n, t in split_text(text)]


# ---- main ----------------------------------------------------------------

def context(text: str, token: str, width: int = 28) -> str:
    i = text.find(token)
    if i < 0:
        return token
    return " ".join(text[max(0, i - width): i + len(token) + width].split())


def main() -> int:
    ap = argparse.ArgumentParser(description="Check that slide/poster numbers and equations trace to the paper.")
    ap.add_argument("--slides", required=True, help=".tex, .md, .txt or .pptx")
    ap.add_argument("--source", required=True, nargs="+", help="paper text: .tex, .md, .txt, .pdf")
    ap.add_argument("--include-small", action="store_true", help="also check single-digit integers (default: skipped)")
    ap.add_argument("--check-figures", action="store_true", help=".tex only: report missing \\includegraphics files")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    slides = Path(args.slides)
    if not slides.is_file():
        print(f"error: no such file: {slides}", file=sys.stderr)
        return 2
    src_text = ""
    for s in args.source:
        p = Path(s)
        if not p.is_file():
            print(f"error: no such source file: {p}", file=sys.stderr)
            return 2
        t = read_text(p)
        src_text += "\n" + (strip_tex_comments(t) if p.suffix.lower() == ".tex" else t)
    src_nums = numbers_in(src_text, ignore_layout=False)
    src_squashed = squash(src_text)

    findings = []
    units = load_units(slides)
    for label, body, is_tex in units:
        for n in sorted(numbers_in(body, ignore_layout=is_tex)):
            if n in src_nums:
                continue
            if not args.include_small and n == n.to_integral_value() and abs(n) < 10:
                continue
            findings.append({"unit": label, "kind": "NUMBER", "item": format(n, "f"), "context": context(clean_for_numbers(body), format(n, "f"))})
        if is_tex:
            for eq in equations_in(body):
                if squash(eq) not in src_squashed:
                    findings.append({"unit": label, "kind": "EQUATION", "item": " ".join(eq.split())[:80],
                                     "context": "not found verbatim in sources (re-typeset or changed?)"})
            if args.check_figures:
                for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body):
                    name = m.group(1)
                    base = slides.parent / name
                    exts = ["", ".png", ".jpg", ".jpeg", ".pdf", ".svg", ".eps"]
                    if not any((Path(str(base) + e)).is_file() for e in exts):
                        findings.append({"unit": label, "kind": "FIGURE", "item": name, "context": "file not found next to the .tex"})

    if args.json:
        print(json.dumps({"slides": str(slides), "units": len(units), "findings": findings}, ensure_ascii=False, indent=2))
    else:
        print(f"# Trace check: {slides.name}\n")
        print(f"units checked: {len(units)} | source numbers indexed: {len(src_nums)} | items to review: {len(findings)}\n")
        for f in findings:
            print(f"- [{f['kind']}] {f['unit']}: {f['item']}   ({f['context']})")
        if not findings:
            print("Nothing to review. This does not prove the claims are right, only that the numbers and equations occur in the sources.")
        else:
            print("\nEach item is a question for the author: derived value, rounding, bad text conversion, or an unsupported number.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
