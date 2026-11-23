#!/usr/bin/env python3
"""Insert a generated table of contents into long reference files that lack one.

  python scripts/add_toc.py            modify files in place
  python scripts/add_toc.py --check    list files that would change; write nothing

A file qualifies when it is under skills/*/references/, has more than 100 lines, and has no
"目录", "Table of contents" or "## Contents" in its first 20 lines. The block is inserted
right after the first level-1 heading (or at the top if there is none) and lists the level-2
headings in order. Fenced code blocks are skipped. Re-running is a no-op.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = ("目录", "table of contents", "## contents")


def has_toc(lines: list[str]) -> bool:
    head = "\n".join(lines[:20]).lower()
    return any(m in head for m in MARK) or "toc" in head


def headings(lines: list[str]) -> list[str]:
    out, fenced = [], False
    for ln in lines:
        if ln.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        m = re.match(r"^##\s+(.+?)\s*#*\s*$", ln)
        if m:
            out.append(m.group(1))
    return out


def process(path: Path, write: bool) -> bool:
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    if len(lines) <= 100 or has_toc(lines):
        return False
    heads = headings(lines)
    if len(heads) < 2:
        return False
    block = ["## 目录", ""] + [f"{i}. {h}" for i, h in enumerate(heads, 1)] + [""]
    idx = next((i for i, ln in enumerate(lines) if ln.startswith("# ")), None)
    pos = (idx + 1) if idx is not None else 0
    # skip a blank line directly after the H1 so the block sits cleanly
    new = lines[:pos] + [""] + block + lines[pos:] if idx is not None else block + lines
    if write:
        path.write_text("\n".join(new), encoding="utf-8", newline="")
    return True


def main() -> int:
    write = "--check" not in sys.argv
    changed = []
    for ref in sorted((ROOT / "skills").glob("*/references/**/*.md")):
        if process(ref, write):
            changed.append(ref.relative_to(ROOT))
    for c in changed:
        print(("updated " if write else "needs toc: ") + str(c))
    print(f"{len(changed)} file(s) {'updated' if write else 'need a table of contents'}")
    return 0 if write or not changed else 1


if __name__ == "__main__":
    sys.exit(main())
