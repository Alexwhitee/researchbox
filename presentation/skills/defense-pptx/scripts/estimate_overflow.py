"""Cross-platform text-overflow heuristic for .pptx (fallback when PowerPoint COM is unavailable).

Usage:
  python estimate_overflow.py --pptx deck.pptx [--tolerance 1.15] [--json out.json]

For every text shape it estimates the height the text needs from the font size, the shape width and
the text itself (CJK characters count one em wide, other characters about half an em), and compares
it with the shape height. It also flags shapes that extend beyond the slide.

This is an estimate, not a rendering. It does not know the real font, autofit, or line spacing.
Treat a hit as "look at this slide", and treat a clean result as "no obvious overflow", never as
proof; the exported-PNG check (scripts/export_pptx_png.ps1, Windows + PowerPoint) is the reliable one.
Exit code: 0 no hits, 1 hits, 2 input error. Needs python-pptx.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

try:
    from pptx import Presentation
    from pptx.util import Pt
except ImportError:
    print("error: python-pptx is required (pip install python-pptx)", file=sys.stderr)
    sys.exit(2)

DEFAULT_PT = 18.0
LINE_SPACING = 1.2
EMU_PER_PT = 12700


def is_wide(ch: str) -> bool:
    o = ord(ch)
    return (0x2E80 <= o <= 0x9FFF) or (0xAC00 <= o <= 0xD7AF) or (0xFF00 <= o <= 0xFFEF) or (0x3000 <= o <= 0x303F)


def iter_shapes(shapes):
    for sh in shapes:
        yield sh
        if hasattr(sh, "shapes"):
            yield from iter_shapes(sh.shapes)


def paragraph_size_pt(par) -> float:
    sizes = [r.font.size.pt for r in par.runs if r.font.size is not None]
    if par.font.size is not None:
        sizes.append(par.font.size.pt)
    return max(sizes) if sizes else DEFAULT_PT


def estimate_height_pt(text_frame, width_pt: float) -> float:
    total = 0.0
    usable = max(width_pt - 14.4, 10.0)  # default left+right inset 0.1 in each
    for par in text_frame.paragraphs:
        size = paragraph_size_pt(par)
        text = "".join(r.text for r in par.runs) or par.text
        if not text:
            total += size * LINE_SPACING
            continue
        width_em = sum(1.0 if is_wide(c) else 0.5 for c in text)
        lines = max(1, -(-int(width_em * size * 1000) // int(usable * 1000)))
        total += lines * size * LINE_SPACING
    return total + 7.2  # default top+bottom inset 0.05 in each


def main() -> int:
    ap = argparse.ArgumentParser(description="Heuristic text-overflow check for a .pptx deck.")
    ap.add_argument("--pptx", required=True)
    ap.add_argument("--tolerance", type=float, default=1.15, help="flag when needed height exceeds shape height times this (default 1.15)")
    ap.add_argument("--json", default="", help="optional JSON output path")
    args = ap.parse_args()
    path = Path(args.pptx)
    if not path.is_file():
        print(f"error: no such file: {path}", file=sys.stderr)
        return 2
    prs = Presentation(str(path))
    sw, sh_ = prs.slide_width, prs.slide_height
    hits = []
    for idx, slide in enumerate(prs.slides, 1):
        for shape in iter_shapes(slide.shapes):
            if shape.left is not None and shape.width is not None:
                if shape.left < 0 or shape.top < 0 or shape.left + shape.width > sw * 1.005 or shape.top + shape.height > sh_ * 1.005:
                    hits.append({"slide": idx, "shape": shape.name, "kind": "OFF_SLIDE", "detail": "shape extends beyond the slide"})
            if not getattr(shape, "has_text_frame", False) or not shape.has_text_frame or not shape.text_frame.text.strip():
                continue
            if shape.width is None or shape.height is None:
                continue
            need = estimate_height_pt(shape.text_frame, shape.width / EMU_PER_PT)
            have = shape.height / EMU_PER_PT
            if need > have * args.tolerance:
                hits.append({"slide": idx, "shape": shape.name, "kind": "TEXT_OVERFLOW",
                             "detail": f"needs about {need:.0f} pt, box is {have:.0f} pt", "text": " ".join(shape.text_frame.text.split())[:60]})
    out = {"pptx": str(path), "slides": len(prs.slides), "hit_count": len(hits), "hits": hits, "note": "heuristic estimate, not a rendering"}
    if args.json:
        Path(args.json).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"# Overflow estimate: {path.name} ({len(prs.slides)} slides, {len(hits)} hit(s); heuristic)")
    for h in hits:
        print(f"- slide {h['slide']} [{h['kind']}] {h['shape']}: {h['detail']}" + (f"  \"{h['text']}\"" if h.get("text") else ""))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
