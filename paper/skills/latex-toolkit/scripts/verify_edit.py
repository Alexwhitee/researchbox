#!/usr/bin/env python3
"""Verify that a prose edit to a LaTeX file left its protected structure intact.

  python verify_edit.py BEFORE.tex AFTER.tex [--allow-cite-move] [--json]

Compares the two versions and reports any change in:
  - citation keys (multiset across \\cite, \\citep, \\citet, \\autocite, ...)
  - \\ref-family keys, \\label keys
  - math: number of inline/display math spans and their exact content
  - environment begin/end sequence
  - custom or non-prose commands (\\includegraphics, \\caption text excluded)
  - numbers appearing in prose (any digit sequence added or removed)
  - comments (% lines) added or removed

Exit 0 when nothing protected changed, 1 otherwise, 2 on bad input.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

CITE_CMD = re.compile(r"\\(?:[Cc]ite[a-zA-Z]*|[Pp]arencite|[Tt]extcite|[Aa]utocite|[Ff]ootcite|nocite)\s*(?:\[[^\]]*\]\s*){0,2}\{([^}]*)\}")
REF_CMD = re.compile(r"\\(?:[Cc]?ref|[Aa]utoref|[Ee]qref|[Nn]ameref|[Vv]ref|pageref|cpageref)\*?\s*\{([^}]*)\}")
LABEL_CMD = re.compile(r"\\label\s*\{([^}]*)\}")
ENV = re.compile(r"\\(begin|end)\s*\{([^}]*)\}")
INCLUDE = re.compile(r"\\(?:includegraphics|input|include|bibliography|addbibresource)\s*(?:\[[^\]]*\])?\s*\{[^}]*\}")
COMMENT = re.compile(r"(?<!\\)%.*$", re.M)
MATH_DISPLAY = re.compile(r"\$\$.*?\$\$|\\\[.*?\\\]", re.S)
MATH_INLINE = re.compile(r"(?<!\\)\$(?!\$)(.+?)(?<!\\)\$|\\\((.+?)\\\)", re.S)
MATH_ENVS = ("equation", "align", "gather", "multline", "eqnarray", "displaymath", "split")


def keys(pattern: re.Pattern, text: str) -> Counter:
    c: Counter = Counter()
    for m in pattern.finditer(text):
        for k in m.group(1).split(","):
            k = k.strip()
            if k:
                c[k] += 1
    return c


def math_spans(text: str) -> Counter:
    t = COMMENT.sub("", text)
    spans: Counter = Counter()
    for env in MATH_ENVS:
        for m in re.finditer(rf"\\begin\{{{env}\*?\}}.*?\\end\{{{env}\*?\}}", t, re.S):
            spans[re.sub(r"\s+", " ", m.group(0))] += 1
        t = re.sub(rf"\\begin\{{{env}\*?\}}.*?\\end\{{{env}\*?\}}", " ", t, flags=re.S)
    for m in MATH_DISPLAY.finditer(t):
        spans[re.sub(r"\s+", " ", m.group(0))] += 1
    t = MATH_DISPLAY.sub(" ", t)
    for m in MATH_INLINE.finditer(t):
        spans[re.sub(r"\s+", " ", m.group(0))] += 1
    return spans


def prose_numbers(text: str) -> Counter:
    t = COMMENT.sub("", text)
    t = MATH_DISPLAY.sub(" ", t)
    t = MATH_INLINE.sub(" ", t)
    t = re.sub(r"\\(?:label|ref|cref|Cref|eqref|cite[a-z]*|input|include|includegraphics|bibliography)\s*(?:\[[^\]]*\])?\{[^}]*\}", " ", t)
    t = re.sub(r"\\[a-zA-Z]+\s*\[[^\]]*\]", " ", t)  # option lists such as [width=0.9\linewidth]
    return Counter(re.findall(r"\d+(?:[.,]\d+)?", t))


def diff_counter(a: Counter, b: Counter) -> dict:
    removed = {k: a[k] - b.get(k, 0) for k in a if a[k] > b.get(k, 0)}
    added = {k: b[k] - a.get(k, 0) for k in b if b[k] > a.get(k, 0)}
    return {"removed": removed, "added": added} if (removed or added) else {}


def analyze(before: str, after: str, allow_cite_move: bool) -> dict:
    out: dict = {}
    b, a = COMMENT.sub("", before), COMMENT.sub("", after)
    for name, pat in (("cite_keys", CITE_CMD), ("ref_keys", REF_CMD), ("labels", LABEL_CMD)):
        d = diff_counter(keys(pat, b), keys(pat, a))
        if d:
            out[name] = d
    seq_b = [m.groups() for m in ENV.finditer(b)]
    seq_a = [m.groups() for m in ENV.finditer(a)]
    if seq_b != seq_a:
        out["environments"] = {"before": len(seq_b), "after": len(seq_a),
                               "diff": diff_counter(Counter(map(str, seq_b)), Counter(map(str, seq_a)))}
    d = diff_counter(Counter(INCLUDE.findall(b)), Counter(INCLUDE.findall(a)))
    if d:
        out["includes"] = d
    d = diff_counter(math_spans(before), math_spans(after))
    if d:
        out["math"] = d
    d = diff_counter(prose_numbers(before), prose_numbers(after))
    if d:
        out["numbers_in_prose"] = d
    cb, ca = Counter(COMMENT.findall(before)), Counter(COMMENT.findall(after))
    d = diff_counter(cb, ca)
    if d:
        out["comments"] = d
    if allow_cite_move:
        out.pop("cite_keys", None) if not out.get("cite_keys") else None
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--allow-cite-move", action="store_true",
                    help="reserved for the rare edit that intentionally relocates a citation; "
                         "the key multiset must still match")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        before = Path(args.before).read_text(encoding="utf-8")
        after = Path(args.after).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    res = analyze(before, after, args.allow_cite_move)
    if args.json:
        print(json.dumps(res, indent=2))
    elif not res:
        print("verify_edit: protected structure unchanged (cites, refs, labels, math, environments, includes, numbers, comments)")
    else:
        print("verify_edit: protected structure CHANGED")
        for k, v in res.items():
            print(f"  {k}: {json.dumps(v, ensure_ascii=False)}")
    return 1 if res else 0


if __name__ == "__main__":
    sys.exit(main())
