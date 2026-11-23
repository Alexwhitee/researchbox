#!/usr/bin/env python3
"""Search the bundled OpenTikZ-style library (assets/library/catalog.json).

  python find_library.py "attention"                  keyword search (name, id, tags, description)
  python find_library.py --type template --domain ml  filter
  python find_library.py --id flowchart --show        print the item's files and edit_contract
  python find_library.py --id flowchart --copy figures/   copy the item's .tex into a project dir

The library is read-only: --copy writes only to the destination you give, never into the library.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent / "assets" / "library"


def load():
    p = LIB / "catalog.json"
    if not p.is_file():
        sys.exit(f"catalog not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def flat(v):
    return " ".join(map(str, v)) if isinstance(v, (list, tuple)) else str(v or "")


def score(item, terms):
    hay = {
        "id": item.get("id", ""), "name": item.get("name", ""), "tags": flat(item.get("tags")),
        "domain": flat(item.get("domain")), "description": item.get("description", ""),
    }
    s = 0
    for t in terms:
        t = t.lower()
        for field, w in (("id", 5), ("name", 4), ("tags", 3), ("domain", 2), ("description", 1)):
            if t in hay[field].lower():
                s += w
    return s


def item_dir(item):
    return LIB / item["path"]


def tex_files(item):
    return sorted(item_dir(item).glob("*.tex"))


def meta_file(item):
    for n in ("template.meta.json", "figure.meta.json", "icon.meta.json"):
        if (item_dir(item) / n).is_file():
            return item_dir(item) / n
    ms = sorted(item_dir(item).glob("*.meta.json"))
    return ms[0] if ms else None


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="*", help="keywords (all scored; items with score 0 are dropped)")
    ap.add_argument("--type", choices=["icon", "template", "example"])
    ap.add_argument("--domain")
    ap.add_argument("--id", help="exact item id")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--show", action="store_true", help="print files and edit_contract of --id")
    ap.add_argument("--copy", metavar="DIR", help="copy the item's .tex files into DIR (needs --id)")
    a = ap.parse_args()

    cat = load()
    if a.type:
        cat = [c for c in cat if c.get("type") == a.type]
    if a.domain:
        cat = [c for c in cat if a.domain.lower() in flat(c.get("domain")).lower()]

    if a.id:
        hits = [c for c in cat if c.get("id") == a.id]
        if not hits:
            print(f"no item with id {a.id!r}")
            return 1
        it = hits[0]
        if a.show:
            print(f"{it['type']} {it['id']}: {it.get('name')}\npath: {it['path']}")
            print("files:", ", ".join(p.name for p in item_dir(it).iterdir()))
            mf = meta_file(it)
            meta = json.loads(mf.read_text(encoding="utf-8")) if mf else {}
            ec = meta.get("edit_contract") or it.get("edit_contract")
            print("edit_contract:", json.dumps(ec, ensure_ascii=False, indent=1) if ec else "(none: edit under the hard rules)")
        if a.copy:
            dest = Path(a.copy)
            dest.mkdir(parents=True, exist_ok=True)
            for t in tex_files(it):
                out = dest / (f"{it['id']}.tex" if len(tex_files(it)) == 1 else t.name)
                shutil.copyfile(t, out)
                print(f"copied {t.name} -> {out}")
        if not a.show and not a.copy:
            print(json.dumps(it, ensure_ascii=False, indent=1))
        return 0

    rows = [(score(c, a.query) if a.query else 1, c) for c in cat]
    rows = [r for r in rows if r[0] > 0]
    rows.sort(key=lambda r: (-r[0], r[1].get("id", "")))
    if not rows:
        print("no match")
        return 1
    for s, c in rows[: a.limit]:
        d = (c.get("description") or "").replace("\n", " ")
        print(f"{c['type']:8} {c['id']:28} {c.get('name', '')[:40]:40} [{flat(c.get('domain'))}]\n         {d[:110]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
