#!/usr/bin/env python3
"""Build an editable academic poster (.pptx) from a JSON spec.

Usage:
  python build_poster_pptx.py --spec poster.json --out poster.pptx
  python build_poster_pptx.py --spec poster.json --out poster.pptx --size A1-portrait

Spec (JSON, UTF-8):
{
  "title": "...", "authors": "...", "affiliations": "...", "contact": "...",
  "size": "A0-landscape",                    # or {"width_in": 46.8, "height_in": 33.1}
  "columns": 3,                              # 2 to 4
  "theme": {"primary": "1F3A5F", "accent": "C0392B"},
  "font": "Arial",                           # optional; default: the template font
  "sections": [
    {"heading": "Background", "column": 1,   # column optional (default: balanced)
     "bullets": ["short point", "short point"],
     "figures": [{"path": "figs/a.png", "caption": "Figure 1. ..."}],
     "takeaway": "one boxed sentence"}       # optional
  ]
}
Figure paths are resolved relative to the spec file. A missing figure becomes a visible
PLACEHOLDER box, never an invented picture. Sizes: A0/A1/A2 landscape or portrait, "36x48in", "48x36in".
Venue rules for poster size override these presets.

The script lays out and sets text; it does not judge the content. Run poster_budget.py on the copy
first and check_trace.py on the result. If text will not fit even at the minimum font size it says so
(stderr, "FIT WARNING") and leaves the text as written: shorten the copy, do not shrink it further.
Needs python-pptx and Pillow.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

try:
    from PIL import Image
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Emu, Inches, Pt
except ImportError as exc:
    print(f"error: {exc.name or 'a dependency'} is required (pip install python-pptx Pillow)", file=sys.stderr)
    sys.exit(2)

MM = 1 / 25.4
SIZES_IN = {
    "A0": (841 * MM, 1189 * MM), "A1": (594 * MM, 841 * MM), "A2": (420 * MM, 594 * MM),
}
MIN_BODY_PT = 24.0


def parse_size(spec_size) -> tuple[float, float]:
    if isinstance(spec_size, dict):
        return float(spec_size["width_in"]), float(spec_size["height_in"])
    s = str(spec_size or "A0-landscape").lower().replace(" ", "")
    if "x" in s and s.endswith("in"):
        a, b = s[:-2].split("x")
        return float(a), float(b)
    name, _, orient = s.partition("-")
    short, long_ = sorted(SIZES_IN[name.upper()])
    return (long_, short) if orient != "portrait" else (short, long_)


def rgb(hex_: str) -> RGBColor:
    h = hex_.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def is_wide(ch: str) -> bool:
    o = ord(ch)
    return (0x2E80 <= o <= 0x9FFF) or (0xAC00 <= o <= 0xD7AF) or (0xFF00 <= o <= 0xFFEF)


def text_height_pt(lines: list[str], size_pt: float, width_pt: float, spacing: float = 1.25) -> float:
    usable = max(width_pt - 2 * 0.15 * 72 - size_pt, 10.0)  # insets + bullet indent
    total = 0.0
    for ln in lines:
        em = sum(1.0 if is_wide(c) else 0.55 for c in ln) or 1.0
        n = max(1, -(-int(em * size_pt * 100) // int(usable * 100)))
        total += n * size_pt * spacing + 0.35 * size_pt  # paragraph gap
    return total + 0.3 * 72


def add_box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    sh = slide.shapes.add_shape(shape, Emu(int(x)), Emu(int(y)), Emu(int(w)), Emu(int(h)))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(2)
    sh.shadow.inherit = False
    return sh


def set_text(shape, paras: list[str], size_pt: float, color: RGBColor, bold=False, align=PP_ALIGN.LEFT,
             font: str | None = None, bullets=False, anchor=MSO_ANCHOR.TOP):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.15)
    tf.margin_top = tf.margin_bottom = Inches(0.08)
    for i, p_text in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = ("• " + p_text) if bullets else p_text
        run.font.size = Pt(size_pt)
        run.font.bold = bold
        run.font.color.rgb = color
        if font:
            run.font.name = font
        if bullets:
            p.space_after = Pt(size_pt * 0.35)


def add_figure(slide, path: Path | None, x, y, w, h, label: str, primary, font):
    if path is not None and path.is_file():
        with Image.open(path) as im:
            iw, ih = im.size
        scale = min(w / iw, h / ih)
        pw, ph = iw * scale, ih * scale
        slide.shapes.add_picture(str(path), Emu(int(x + (w - pw) / 2)), Emu(int(y + (h - ph) / 2)), Emu(int(pw)), Emu(int(ph)))
        return True
    box = add_box(slide, x, y, w, h, fill=RGBColor(0xEE, 0xEE, 0xEE), line=RGBColor(0x99, 0x99, 0x99))
    set_text(box, [f"PLACEHOLDER: figure not found ({label})"], 24, RGBColor(0x66, 0x66, 0x66), align=PP_ALIGN.CENTER, font=font, anchor=MSO_ANCHOR.MIDDLE)
    return False


def weight(sec: dict) -> float:
    w = sum(len(b) for b in sec.get("bullets", [])) / 40.0 + 2.0
    w += 6.0 * len(sec.get("figures", []))
    if sec.get("takeaway"):
        w += 2.0
    return w


def assign_columns(sections: list[dict], ncols: int) -> list[list[dict]]:
    cols: list[list[dict]] = [[] for _ in range(ncols)]
    loads = [0.0] * ncols
    for s in sections:
        if s.get("column"):
            i = min(max(int(s["column"]) - 1, 0), ncols - 1)
        else:
            i = loads.index(min(loads))
        cols[i].append(s)
        loads[i] += weight(s)
    return cols


def build(spec: dict, spec_dir: Path, out: Path) -> dict:
    W_in, H_in = parse_size(spec.get("size"))
    ncols = int(spec.get("columns", 3))
    if not 2 <= ncols <= 4:
        raise SystemExit("error: columns must be 2 to 4")
    theme = spec.get("theme", {})
    primary = rgb(theme.get("primary", "1F3A5F"))
    accent = rgb(theme.get("accent", "C0392B"))
    font = spec.get("font")
    white = RGBColor(255, 255, 255)
    dark = RGBColor(0x22, 0x22, 0x22)

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W_in), Inches(H_in)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    W, H = Inches(W_in), Inches(H_in)
    short = min(W_in, H_in)
    body_pt = max(MIN_BODY_PT, 0.0125 * short * 72)
    head_pt = body_pt * 1.6
    title_pt = body_pt * 3.0
    margin = Inches(0.025 * short)
    gap = Inches(0.012 * short)

    header_h = int(H * 0.13)
    hdr = add_box(slide, 0, 0, W, header_h, fill=primary)
    title_box = slide.shapes.add_textbox(Emu(int(margin)), Emu(int(header_h * 0.06)), Emu(int(W - 2 * margin)), Emu(int(header_h * 0.58)))
    set_text(title_box, [spec["title"]], title_pt, white, bold=True, align=PP_ALIGN.CENTER, font=font, anchor=MSO_ANCHOR.MIDDLE)
    sub = [x for x in (spec.get("authors"), spec.get("affiliations")) if x]
    if sub:
        sb = slide.shapes.add_textbox(Emu(int(margin)), Emu(int(header_h * 0.66)), Emu(int(W - 2 * margin)), Emu(int(header_h * 0.30)))
        set_text(sb, sub, body_pt, white, align=PP_ALIGN.CENTER, font=font, anchor=MSO_ANCHOR.MIDDLE)

    foot_h = int(H * 0.04) if spec.get("contact") else 0
    if foot_h:
        add_box(slide, 0, H - foot_h, W, foot_h, fill=primary)
        fb = slide.shapes.add_textbox(Emu(int(margin)), Emu(int(H - foot_h)), Emu(int(W - 2 * margin)), Emu(foot_h))
        set_text(fb, [spec["contact"]], body_pt * 0.9, white, align=PP_ALIGN.CENTER, font=font, anchor=MSO_ANCHOR.MIDDLE)

    top = header_h + gap
    avail_h = H - top - foot_h - gap - margin
    col_w = (W - 2 * margin - (ncols - 1) * gap) / ncols
    columns = assign_columns(spec["sections"], ncols)
    warnings: list[str] = []
    n_placeholders = 0
    head_h = int(head_pt * 1.9 * 12700)

    for ci, secs in enumerate(columns):
        if not secs:
            continue
        x = margin + ci * (col_w + gap)
        total_w = sum(weight(s) for s in secs)
        y = top
        for s in secs:
            sec_h = (avail_h - (len(secs) - 1) * gap) * weight(s) / total_w
            hb = add_box(slide, x, y, col_w, head_h, fill=primary)
            set_text(hb, [s["heading"]], head_pt, white, bold=True, font=font, anchor=MSO_ANCHOR.MIDDLE)
            body_top = y + head_h
            body_h = sec_h - head_h
            add_box(slide, x, body_top, col_w, body_h, line=primary)
            inner_x, inner_w = x + Inches(0.1), col_w - Inches(0.2)
            cursor = body_top + Inches(0.05)
            bullets = s.get("bullets", [])
            figs = s.get("figures", [])
            tk = s.get("takeaway")
            tk_h = int(body_pt * 1.4 * 12700 * (1 + len(tk) * body_pt * 0.55 / max(inner_w / 12700 - 20, 50))) if tk else 0
            if bullets:
                share = 0.45 if figs else 1.0
                bh = (body_h - tk_h - Inches(0.1)) * share
                size = body_pt * 1.6  # start large, shrink until the text fits (never below MIN_BODY_PT)
                while size > MIN_BODY_PT and text_height_pt(bullets, size, inner_w / 12700) > bh / 12700:
                    size -= 1
                if text_height_pt(bullets, size, inner_w / 12700) > bh / 12700:
                    warnings.append(f"FIT WARNING: section '{s['heading']}' text may not fit at {size:.0f} pt: shorten it")
                tb = slide.shapes.add_textbox(Emu(int(inner_x)), Emu(int(cursor)), Emu(int(inner_w)), Emu(int(bh)))
                set_text(tb, bullets, size, dark, font=font, bullets=True)
                cursor += bh
            if figs:
                fig_total = body_h - (cursor - body_top) - tk_h - Inches(0.1)
                per = fig_total / len(figs)
                for f in figs:
                    cap_h = int(body_pt * 0.9 * 1.4 * 12700) if f.get("caption") else 0
                    p = (spec_dir / f["path"]) if f.get("path") else None
                    ok = add_figure(slide, p, inner_x, cursor, inner_w, per - cap_h - Inches(0.05), f.get("path", "?"), primary, font)
                    n_placeholders += 0 if ok else 1
                    if cap_h:
                        cb = slide.shapes.add_textbox(Emu(int(inner_x)), Emu(int(cursor + per - cap_h - Inches(0.05))), Emu(int(inner_w)), Emu(cap_h))
                        set_text(cb, [f["caption"]], body_pt * 0.8, RGBColor(0x44, 0x44, 0x44), align=PP_ALIGN.CENTER, font=font)
                    cursor += per
            if tk:
                kb = add_box(slide, inner_x, body_top + body_h - tk_h - Inches(0.08), inner_w, tk_h, fill=accent)
                set_text(kb, [tk], body_pt, white, bold=True, align=PP_ALIGN.CENTER, font=font, anchor=MSO_ANCHOR.MIDDLE)
            y += sec_h + gap

    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return {"out": str(out), "size_in": [round(W_in, 1), round(H_in, 1)], "columns": ncols,
            "body_pt": round(body_pt), "placeholders": n_placeholders, "warnings": warnings}


def main() -> int:
    ap = argparse.ArgumentParser(description="Build an editable poster .pptx from a JSON spec.")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default="", help="override spec size, for example A1-portrait or 36x48in")
    args = ap.parse_args()
    sp = Path(args.spec)
    if not sp.is_file():
        print(f"error: no such file: {sp}", file=sys.stderr)
        return 2
    spec = json.loads(sp.read_text(encoding="utf-8"))
    for key in ("title", "sections"):
        if key not in spec:
            print(f"error: spec is missing '{key}'", file=sys.stderr)
            return 2
    if args.size:
        spec["size"] = args.size
    info = build(spec, sp.resolve().parent, Path(args.out))
    for w in info["warnings"]:
        print(w, file=sys.stderr)
    print(json.dumps(info, ensure_ascii=False))
    return 1 if info["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
