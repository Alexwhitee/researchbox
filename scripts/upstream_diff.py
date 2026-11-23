#!/usr/bin/env python3
"""Compare the Supervisor-Skills upstream copy with its skills inside paper/.

Informational: it reports what differs and never changes a file. Line endings are ignored
(the upstream copy uses CRLF, this repository uses LF). Local-only files that every skill is
expected to have (PROVENANCE.md, agents/openai.yaml) are not reported.

  python scripts/upstream_diff.py            # one line per skill
  python scripts/upstream_diff.py -v         # plus the changed lines of text files
"""

from __future__ import annotations

import argparse
import difflib
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_UPSTREAM = REPO.parent / f"{REPO.name}-extras" / "Supervisor-Skills"  # not part of this repository
LOCAL_ONLY = {"PROVENANCE.md", "agents/openai.yaml"}


def local_root() -> Path:
    root = REPO / "paper" / "skills"
    if not root.is_dir():
        raise SystemExit(f"paper/skills not found at {root}")
    return root


def files(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


def text_lines(path: Path) -> list[str] | None:
    try:
        return path.read_bytes().decode("utf-8").replace("\r\n", "\n").split("\n")
    except UnicodeDecodeError:
        return None


def compare(up: Path, lo: Path, verbose: bool) -> tuple[list[str], list[str]]:
    summary, detail = [], []
    uf, lf = files(up), files(lo)
    for rel in sorted(uf - lf):
        summary.append(f"missing locally: {rel}")
    for rel in sorted(lf - uf - LOCAL_ONLY):
        summary.append(f"local only: {rel}")
    for rel in sorted(uf & lf):
        a, b = text_lines(up / rel), text_lines(lo / rel)
        if a is None or b is None:
            if (up / rel).read_bytes() != (lo / rel).read_bytes():
                summary.append(f"binary differs: {rel}")
            continue
        if a != b:
            diff = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
            added = sum(1 for l in diff if l[0] == "+")
            removed = sum(1 for l in diff if l[0] == "-")
            summary.append(f"changed: {rel} (+{added} -{removed})")
            if verbose:
                detail += [f"    {rel}: {l}" for l in diff[:40]]
    return summary, detail


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--upstream", type=Path, default=None,
                    help="path of the Supervisor-Skills clone (default: $SUPERVISOR_SKILLS_DIR, else " + str(DEFAULT_UPSTREAM) + ")")
    args = ap.parse_args()
    clone = args.upstream or Path(os.environ.get("SUPERVISOR_SKILLS_DIR", DEFAULT_UPSTREAM))
    UPSTREAM = clone / "skills"
    if not UPSTREAM.is_dir():
        print(f"upstream copy not found at {UPSTREAM}; clone it there first (it is not tracked in this repository)")
        return 2
    lo_root = local_root()
    identical = 0
    for d in sorted(p for p in UPSTREAM.iterdir() if (p / "SKILL.md").is_file()):
        lo = lo_root / d.name
        if not lo.is_dir():
            print(f"{d.name}: not present locally")
            continue
        summary, detail = compare(d, lo, args.verbose)
        if not summary:
            identical += 1
            print(f"{d.name}: identical (ignoring line endings)")
            continue
        print(f"{d.name}:")
        for s in summary:
            print(f"  {s}")
        for line in detail:
            print(line)
    print(f"\n{identical} of {sum(1 for p in UPSTREAM.iterdir() if (p / 'SKILL.md').is_file())} upstream skills identical")
    return 0


if __name__ == "__main__":
    sys.exit(main())
