#!/usr/bin/env python3
"""Check a poster's copy against a text budget before layout.

Usage:
  python poster_budget.py --copy poster-copy.md [--max-total-words 800] [--json]

poster-copy.md format: a level-1 heading is the poster title; each level-2 heading is a section;
the section body is bullet lines (- or *), plain sentences, optional lines `Figure: path | caption`
and an optional line `Takeaway: ...`. Words are counted as: Latin words + CJK characters / 1.8
(a rough Chinese-to-word conversion).

The defaults are conventional rules of thumb for poster text, not venue rules: about 300 to 800
words in total, at most 5 to 7 sections, at most about 60 words per section, bullets of at most
about 20 words, at least one figure per two sections, and one takeaway. Change them with the
options. A venue's own poster guidelines override all of this.
Exit code: 0 within budget, 1 items to review, 2 input error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

CJK = re.compile(r"[⺀-鿿가-힯＀-￯]")
LATIN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'\-.%]*")


def words(text: str) -> float:
    return len(LATIN.findall(text)) + len(CJK.findall(text)) / 1.8


def parse(text: str):
    title = ""
    sections = []
    cur = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            cur = {"heading": line[3:].strip(), "bullets": [], "figures": [], "takeaway": "", "prose": []}
            sections.append(cur)
        elif cur is not None and line.strip():
            s = line.strip()
            if re.match(r"(?i)^figure\s*[:：]", s):
                cur["figures"].append(s.split(":", 1)[-1].split("：", 1)[-1].strip())
            elif re.match(r"(?i)^takeaway\s*[:：]", s):
                cur["takeaway"] = re.split(r"[:：]", s, 1)[1].strip()
            elif s[0] in "-*":
                cur["bullets"].append(s[1:].strip())
            else:
                cur["prose"].append(s)
    return title, sections


def main() -> int:
    ap = argparse.ArgumentParser(description="Poster text budget check.")
    ap.add_argument("--copy", required=True)
    ap.add_argument("--min-total-words", type=int, default=0)
    ap.add_argument("--max-total-words", type=int, default=800)
    ap.add_argument("--max-sections", type=int, default=7)
    ap.add_argument("--max-section-words", type=int, default=60)
    ap.add_argument("--max-bullet-words", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Path(args.copy)
    if not p.is_file():
        print(f"error: no such file: {p}", file=sys.stderr)
        return 2
    title, secs = parse(p.read_text(encoding="utf-8"))
    if not secs:
        print("error: no '## section' headings found", file=sys.stderr)
        return 2
    items, rows, total = [], [], words(title)
    for s in secs:
        body = s["bullets"] + s["prose"]
        w = sum(words(b) for b in body) + words(s["takeaway"])
        total += w
        rows.append({"section": s["heading"], "words": round(w), "bullets": len(s["bullets"]), "figures": len(s["figures"])})
        if w > args.max_section_words:
            items.append(f"section '{s['heading']}': {w:.0f} words (> {args.max_section_words}); cut or move detail to the paper")
        for b in s["bullets"]:
            if words(b) > args.max_bullet_words:
                items.append(f"section '{s['heading']}': a bullet has {words(b):.0f} words (> {args.max_bullet_words}): \"{b[:40]}...\"")
        if s["prose"] and len(" ".join(s["prose"])) > 200:
            items.append(f"section '{s['heading']}': long prose block; poster text should be short points that support the figure")
        if not s["bullets"] and not s["figures"] and not s["prose"]:
            items.append(f"section '{s['heading']}': empty")
    nfig = sum(r["figures"] for r in rows)
    if len(secs) > args.max_sections:
        items.append(f"{len(secs)} sections (> {args.max_sections}); merge sections")
    if total > args.max_total_words:
        items.append(f"total {total:.0f} words (> {args.max_total_words})")
    if total < args.min_total_words:
        items.append(f"total {total:.0f} words (< {args.min_total_words})")
    if nfig * 2 < len(secs):
        items.append(f"{nfig} figure(s) for {len(secs)} sections; a poster is figure-led, aim for at least one per two sections")
    if not any(s["takeaway"] for s in secs):
        items.append("no 'Takeaway:' line: state the one claim the poster should leave")
    if args.json:
        print(json.dumps({"title": title, "total_words": round(total), "sections": rows, "items": items}, ensure_ascii=False, indent=2))
    else:
        print(f"# Poster budget: {p.name}\n\ntitle: {title}\ntotal words: {total:.0f} | sections: {len(secs)} | figures: {nfig}\n")
        for r in rows:
            print(f"- {r['section']}: {r['words']} words, {r['bullets']} bullets, {r['figures']} figure(s)")
        print()
        for i in items:
            print(f"! {i}")
        if not items:
            print("Within budget (rules of thumb; the venue's guidelines override).")
    return 1 if items else 0


if __name__ == "__main__":
    sys.exit(main())
