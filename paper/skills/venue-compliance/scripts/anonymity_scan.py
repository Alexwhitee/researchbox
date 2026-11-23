#!/usr/bin/env python3
"""Venue-agnostic double-blind leak scanner for LaTeX or Markdown sources.

Python 3.9+, standard library only. Candidate finder, not a verdict: every hit needs
a human or model judgment (see references/anonymity.md). Categories follow the
double-blind scan in Great-AAAI-Writing-Skills modules/review/04-aaai-double-blind.md
(HansonLegacy, MIT License), rewritten as a portable script.

  python anonymity_scan.py paper.tex [more files or dirs] [--name "Jane Doe"] [--json]

--name may repeat; use author names, lab names, institution names, project names.
Exit code: 0 no candidates, 1 candidates found, 2 usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

EXTS = {".tex", ".md", ".markdown", ".txt", ".bib"}

CHECKS = [
    ("email", "high", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("orcid-or-profile-id", "high", re.compile(r"orcid\.org/\d|scholar\.google\.|dblp\.org/pid|\bORCID\b", re.I)),
    ("local-path", "high", re.compile(r"(?:[A-Za-z]:\\+(?:Users|Documents)|/Users/\w+|/home/\w+|/mnt/[a-z]/)")),
    ("personal-or-lab-link", "high", re.compile(r"https?://(?:www\.)?(?:github\.com/[\w.-]+|gitlab\.com/[\w.-]+|[\w-]+\.github\.io|sites\.google\.com|huggingface\.co/[\w.-]+)", re.I)),
    ("self-reference", "high", re.compile(r"\b(?:our (?:previous|prior|earlier|recent) (?:work|paper|study|studies|framework)|we (?:previously|have previously|recently) (?:proposed|showed|introduced|developed)|in our (?:previous|prior|earlier) )", re.I)),
    ("funding-or-grant", "medium", re.compile(r"\b(?:supported by|funded by|grant (?:no\.?|number)|NSFC|NSF (?:grant|award)|NIH)\b", re.I)),
    ("acknowledgments-heading", "medium", re.compile(r"\\section\*?\{\s*Acknowledg(?:e)?ments?\s*\}|^#+\s*Acknowledg", re.I | re.M)),
    ("thanks-or-footnote-author", "medium", re.compile(r"\\thanks\s*\{")),
    ("anonymous-hosting-hint", "info", re.compile(r"anonymous\.4open\.science|code will be released", re.I)),
    ("comment-with-personal-note", "medium", re.compile(r"^\s*%\s*(?:TODO|FIXME|NOTE|author|email)\b.*$", re.I | re.M)),
    ("cjk-or-bilingual", "low", re.compile(r"[\u4e00-\u9fff]")),
]


def collect(paths):
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.suffix.lower() in EXTS:
                    yield f
        elif p.is_file():
            yield p
        else:
            print(f"not found: {raw}", file=sys.stderr)


def scan_file(path: Path, names):
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = []
    patterns = list(CHECKS)
    for n in names:
        patterns.append(("supplied-name", "high", re.compile(re.escape(n), re.I)))
    for cat, sev, rx in patterns:
        for m in rx.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            snippet = text[max(0, m.start() - 30): m.end() + 30].replace("\n", " ")
            hits.append({"file": str(path), "line": line, "category": cat, "severity": sev, "match": m.group(0)[:80], "context": snippet})
    return hits


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--name", action="append", default=[], help="identity string to search for; repeatable")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    files = list(collect(args.paths))
    if not files:
        print("no scannable files", file=sys.stderr)
        return 2
    hits = [h for f in files for h in scan_file(f, args.name)]
    order = {"high": 0, "medium": 1, "low": 2, "info": 3}
    hits.sort(key=lambda h: (order[h["severity"]], h["file"], h["line"]))
    if args.json:
        print(json.dumps({"files_scanned": len(files), "candidates": hits}, ensure_ascii=False, indent=2))
    else:
        print(f"anonymity scan: {len(files)} file(s), {len(hits)} candidate(s). Candidates only; judge each one.")
        for h in hits:
            print(f"[{h['severity']}] {h['category']} {h['file']}:{h['line']}: {h['match']!r}")
    return 1 if any(h["severity"] != "info" for h in hits) else 0


if __name__ == "__main__":
    raise SystemExit(main())
