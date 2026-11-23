#!/usr/bin/env python3
"""Validate a .drawio file (draw.io / diagrams.net XML) without the draw.io app. Stdlib only.

  python validate_drawio.py figure.drawio            human-readable report
  python validate_drawio.py figure.drawio --json     machine-readable
  python validate_drawio.py figure.drawio --strict   warnings also fail

Checks (ERROR fails, WARN fails only with --strict):
  E  XML is well-formed; root is <mxfile> or <mxGraphModel>; compressed diagrams are reported
  E  every mxCell id is unique; cells "0" and "1" exist; every parent points to an existing cell
  E  every edge's source/target points to an existing vertex
  E  vertex geometry has numeric width/height > 0
  W  two sibling vertices overlap (containers and their children are exempt)
  W  vertex narrower than the label needs (about 7 px per Latin char, 14 px per CJK char, plus 20 px)
  W  z-order: an edge defined before a vertex that sits under it, or a background container defined after edges
  W  font size below 11 px
  W  horizontal-looking edge between two vertices whose centre y differs by 1..20 px (near-miss, slanted line)
  W  group gap below 60 px between horizontally or vertically adjacent top-level containers

It cannot judge aesthetics. After it passes, still export a preview and look at it.
Exit code: 0 ok, 1 errors (or warnings with --strict), 2 file or parse problem.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CJK = re.compile(r"[㐀-䶿一-鿿぀-ヿ가-힯]")
TAG = re.compile(r"<[^>]*>")


def style_dict(s: str) -> dict:
    d = {}
    for part in (s or "").split(";"):
        if not part:
            continue
        if "=" in part:
            k, v = part.split("=", 1)
            d[k.strip()] = v.strip()
        else:
            d[part.strip()] = "1"
    return d


def label_text(v: str) -> str:
    v = (v or "").replace("<br>", "\n").replace("<br/>", "\n").replace("&nbsp;", " ")
    return TAG.sub("", v)


def text_width(s: str) -> float:
    w = 0.0
    for line in s.split("\n"):
        lw = sum(14 if CJK.match(c) else 7 for c in line)
        w = max(w, lw)
    return w


class Cell:
    def __init__(self, el, order):
        self.el, self.order = el, order
        self.id = el.get("id")
        self.parent = el.get("parent")
        self.value = el.get("value", "")
        self.style = style_dict(el.get("style", ""))
        self.vertex = el.get("vertex") == "1"
        self.edge = el.get("edge") == "1"
        self.source, self.target = el.get("source"), el.get("target")
        g = el.find("mxGeometry")
        self.geo = None
        if g is not None and not self.edge:
            try:
                self.geo = tuple(float(g.get(k, 0) or 0) for k in ("x", "y", "width", "height"))
            except ValueError:
                self.geo = None
            self.geo_raw = g


def find_model(root):
    if root.tag == "mxGraphModel":
        return [root]
    models = []
    for d in root.iter("diagram"):
        m = d.find("mxGraphModel")
        if m is not None:
            models.append(m)
        elif (d.text or "").strip():
            models.append(None)  # compressed
    return models


def validate_model(model) -> tuple[list, list]:
    errors, warns = [], []
    rootel = model.find("root")
    if rootel is None:
        return ["<mxGraphModel> has no <root>"], []
    cells = [Cell(el, i) for i, el in enumerate(rootel.findall("mxCell"))]
    # objects/UserObject wrappers carry cells too
    for i, wrap in enumerate(list(rootel.findall("object")) + list(rootel.findall("UserObject"))):
        inner = wrap.find("mxCell")
        if inner is not None:
            inner.set("id", wrap.get("id", ""))
            inner.set("value", wrap.get("label", inner.get("value", "")))
            cells.append(Cell(inner, 10_000 + i))
    ids = {}
    for c in cells:
        if not c.id:
            errors.append("mxCell without id")
            continue
        if c.id in ids:
            errors.append(f"duplicate id {c.id!r}")
        ids[c.id] = c
    for needed in ("0", "1"):
        if needed not in ids:
            errors.append(f"missing base cell id={needed!r}")
    for c in cells:
        if c.id in ("0",):
            continue
        if c.parent and c.parent not in ids:
            errors.append(f"cell {c.id!r}: parent {c.parent!r} does not exist")
        if c.edge:
            for end, name in ((c.source, "source"), (c.target, "target")):
                if end and end not in ids:
                    errors.append(f"edge {c.id!r}: {name} {end!r} does not exist")
                elif end and not ids[end].vertex:
                    warns.append(f"edge {c.id!r}: {name} {end!r} is not a vertex")
        if c.vertex:
            if c.geo is None or c.geo[2] <= 0 or c.geo[3] <= 0:
                errors.append(f"vertex {c.id!r}: missing or non-positive width/height")

    verts = [c for c in cells if c.vertex and c.geo and c.geo[2] > 0 and c.geo[3] > 0]
    by_parent: dict = {}
    for v in verts:
        by_parent.setdefault(v.parent, []).append(v)

    def abs_geo(c):
        x, y, w, h = c.geo
        p = ids.get(c.parent)
        while p is not None and p.vertex and p.geo:
            x, y = x + p.geo[0], y + p.geo[1]
            p = ids.get(p.parent)
        return x, y, w, h

    # overlap between siblings (skip when either is a container-like background or text-only decoration)
    def decorative(c):
        s = c.style
        return ("text" in s and s.get("fillColor", "none") in ("none", "")) or s.get("container") == "1" \
            or s.get("fillColor") in ("none",) and not label_text(c.value).strip()
    for sibs in by_parent.values():
        for i in range(len(sibs)):
            for j in range(i + 1, len(sibs)):
                a, b = sibs[i], sibs[j]
                if decorative(a) or decorative(b):
                    continue
                ax, ay, aw, ah = abs_geo(a)
                bx, by, bw, bh = abs_geo(b)
                ox = min(ax + aw, bx + bw) - max(ax, bx)
                oy = min(ay + ah, by + bh) - max(ay, by)
                if ox > 2 and oy > 2:
                    # full containment is a deliberate background/card layering, not a collision
                    a_in_b = ax >= bx and ay >= by and ax + aw <= bx + bw and ay + ah <= by + bh
                    b_in_a = bx >= ax and by >= ay and bx + bw <= ax + aw and by + bh <= ay + ah
                    if not (a_in_b or b_in_a):
                        warns.append(f"vertices {a.id!r} and {b.id!r} overlap by {ox:.0f}x{oy:.0f}px")

    # text overflow and font size
    for v in verts:
        txt = label_text(v.value)
        if not txt.strip():
            continue
        fs = v.style.get("fontSize")
        if fs:
            try:
                if float(fs) < 11:
                    warns.append(f"vertex {v.id!r}: fontSize {fs} is below 11")
            except ValueError:
                pass
        wraps = v.style.get("whiteSpace") == "wrap"
        vertical = v.style.get("horizontal") == "0"
        if not wraps and not vertical and "shape" not in v.style:
            need = text_width(txt) + 20
            scale = float(fs) / 12 if fs and re.fullmatch(r"[\d.]+", fs) else 1.0
            if v.geo[2] < need * scale and v.style.get("ellipse") is None:
                warns.append(f"vertex {v.id!r}: width {v.geo[2]:.0f} < about {need * scale:.0f} needed for its label (add whiteSpace=wrap or widen)")

    # z-order: first geometry-bearing cell order of edges vs vertices that are large containers
    edges = [c for c in cells if c.edge]
    if edges:
        first_edge = min(e.order for e in edges)
        for v in verts:
            if v.order > first_edge:
                continue
            big = v.geo[2] * v.geo[3] >= 40000 and v.parent == "1"
            if not big:
                continue
        late_bg = [v for v in verts if v.order > first_edge and v.parent == "1"
                   and v.geo[2] * v.geo[3] >= 40000 and v.style.get("fillColor", "none") not in ("none", "")
                   and not label_text(v.value).strip()]
        for v in late_bg:
            warns.append(f"vertex {v.id!r} looks like a background panel but is defined after edges, so it will cover them (define backgrounds first)")

    # near-horizontal edges
    for e in edges:
        s, t = ids.get(e.source or ""), ids.get(e.target or "")
        if s and t and s.vertex and t.vertex and s.geo and t.geo and not e.el.find("mxGeometry/Array"):
            sx, sy, sw, sh = abs_geo(s)
            tx, ty, tw, th = abs_geo(t)
            dy = abs((sy + sh / 2) - (ty + th / 2))
            horizontal_gap = tx > sx + sw or sx > tx + tw
            if horizontal_gap and 1 <= dy <= 20 and "orthogonalEdgeStyle" not in e.style.get("edgeStyle", ""):
                warns.append(f"edge {e.id!r}: nodes {s.id!r}/{t.id!r} differ in centre y by {dy:.0f}px, the line will look slanted")

    # gap between top-level containers (large vertices with parent=1)
    tops = [v for v in verts if v.parent == "1" and v.geo[2] * v.geo[3] >= 40000]
    for i in range(len(tops)):
        for j in range(i + 1, len(tops)):
            a, b = tops[i], tops[j]
            ax, ay, aw, ah = a.geo
            bx, by, bw, bh = b.geo
            h_overlap = min(ax + aw, bx + bw) - max(ax, bx)
            v_overlap = min(ay + ah, by + bh) - max(ay, by)
            if h_overlap > 0 and v_overlap <= 0:
                gap = -v_overlap
            elif v_overlap > 0 and h_overlap <= 0:
                gap = -h_overlap
            else:
                continue
            if 0 <= gap < 60:
                warns.append(f"containers {a.id!r} and {b.id!r}: gap {gap:.0f}px is below 60 (connector labels get crowded)")
    return errors, warns


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    p = Path(a.file)
    if not p.is_file():
        print(f"no such file: {p}")
        return 2
    try:
        root = ET.fromstring(p.read_text(encoding="utf-8"))
    except ET.ParseError as exc:
        print(f"XML is not well-formed: {exc}")
        return 2
    if root.tag not in ("mxfile", "mxGraphModel"):
        print(f"unexpected root element <{root.tag}>: expected <mxfile> or <mxGraphModel>")
        return 2

    errors, warns = [], []
    models = find_model(root)
    if not models:
        errors.append("no diagram found")
    for i, m in enumerate(models):
        if m is None:
            errors.append(f"diagram {i + 1} is compressed; save it uncompressed (File > Properties > Compressed off) so it can be checked")
            continue
        e, w = validate_model(m)
        tag = f"[diagram {i + 1}] " if len(models) > 1 else ""
        errors += [tag + x for x in e]
        warns += [tag + x for x in w]

    if a.json:
        print(json.dumps({"errors": errors, "warnings": warns}, ensure_ascii=False, indent=1))
    else:
        for e in errors:
            print("ERROR", e)
        for w in warns:
            print("WARN ", w)
        print(f"{len(errors)} error(s), {len(warns)} warning(s)")
    if errors or (a.strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
