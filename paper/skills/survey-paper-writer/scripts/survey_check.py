#!/usr/bin/env python3
r"""Mechanical coverage and citation-hygiene checks for a LaTeX survey. Standard library only.

  python survey_check.py --project-dir DIR [--main main.tex] [--bib ref.bib] [--recent-years 3]
                         [--as-of YEAR] [--min-per-section 5] [--json]

Reports (all derived from the source, none from model memory):
  - cite keys used but missing from the .bib, and .bib entries never cited
  - per-section citation counts and sections below the minimum
  - runs of 3+ consecutive sentences without a citation (abstract exempt)
  - share of cited entries published in the last N years
  - concentration: top-3 authors' share of citations and the most-cited key
  - duplicate titles in the .bib, entries missing core fields

These are triage signals. They do not verify that a reference exists; that is
citation-checker's job. Exit 0 always for a completed analysis (read the report);
2 on bad input.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

CITE = re.compile(r"\\(?:[Cc]ite[a-zA-Z]*|[Pp]arencite|[Tt]extcite|[Aa]utocite)\s*(?:\[[^\]]*\]\s*){0,2}\{([^}]*)\}")
SECTION = re.compile(r"\\(section|subsection)\*?\s*\{([^}]*)\}")
REQUIRED = {"article": ("author", "title", "journal", "year"),
            "inproceedings": ("author", "title", "booktitle", "year"),
            "book": ("title", "publisher", "year"),
            "misc": ("title", "year")}


def strip_comments(t: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", t)


def gather_tex(main: Path) -> str:
    seen: set[Path] = set()

    def load(p: Path) -> str:
        if p in seen or not p.is_file():
            return ""
        seen.add(p)
        t = strip_comments(p.read_text(encoding="utf-8", errors="replace"))

        def sub(m: re.Match) -> str:
            name = m.group(1).strip()
            q = main.parent / name
            q = q if q.is_file() else main.parent / (name + ".tex")
            return "\n" + load(q) + "\n"

        return re.sub(r"\\(?:input|include)\s*\{([^}]*)\}", sub, t)

    return load(main)


def parse_bib(text: str) -> dict[str, dict]:
    entries: dict[str, dict] = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        etype, key = m.group(1).lower(), m.group(2)
        start = m.end()
        nxt = re.search(r"\n@\w+\s*\{", text[start:])
        body = text[start: start + nxt.start()] if nxt else text[start:]
        fields = {}
        for fm in re.finditer(r"(\w+)\s*=\s*(\{(?:[^{}]|\{[^{}]*\})*\}|\"[^\"]*\"|[\w.]+)", body):
            v = fm.group(2).strip()
            if v[:1] in "{\"":
                v = v[1:-1]
            fields[fm.group(1).lower()] = v.strip()
        fields["_type"] = etype
        entries[key] = fields
    return entries


def sentences_with_cites(par: str) -> list[bool]:
    p = re.sub(r"\b(e\.g|i\.e|et al|Fig|Eq|Sec|vs|cf)\.", r"\1", par)
    parts = re.split(r"(?<=[.!?])\s+", p.strip())
    return [bool(CITE.search(s)) for s in parts if len(s.split()) >= 4]


def analyze(main: Path, bib_path: Path | None, recent_years: int, as_of: int, min_per_section: int) -> dict:
    text = gather_tex(main)
    body = text.split("\\begin{document}", 1)[-1]
    abstract = re.search(r"\\begin\{abstract\}.*?\\end\{abstract\}", body, re.S)
    if abstract:
        body = body.replace(abstract.group(0), "")
    body = re.split(r"\\bibliography\{|\\begin\{thebibliography\}|\\printbibliography", body)[0]

    used = Counter()
    for m in CITE.finditer(body):
        for k in m.group(1).split(","):
            if k.strip():
                used[k.strip()] += 1

    # sections
    marks = [(m.start(), m.group(1), m.group(2)) for m in SECTION.finditer(body)]
    per_section = []
    for i, (pos, kind, title) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(body)
        chunk = body[pos:end]
        keys = {k.strip() for m in CITE.finditer(chunk) for k in m.group(1).split(",") if k.strip()}
        if kind == "section":
            per_section.append({"section": title.strip(), "unique_citations": len(keys),
                                "words": len(re.sub(r"\\[a-zA-Z]+|[{}$~]", " ", chunk).split())})

    # uncited runs
    runs = []
    blocks = re.split(r"\n\s*\n", body)
    for bi, block in enumerate(blocks):
        if re.match(r"\s*\\(begin|end|label|caption|section|subsection|includegraphics)", block) and "\\section" not in block[:12]:
            pass
        flags = sentences_with_cites(re.sub(r"\\begin\{(figure|table|equation|align)\*?\}.*?\\end\{\1\*?\}", " ", block, flags=re.S))
        run = 0
        for f in flags:
            run = 0 if f else run + 1
            if run == 3:
                runs.append({"block": bi + 1, "snippet": " ".join(block.split())[:90]})
                break

    res: dict = {"main": main.name, "unique_cited": len(used), "total_cites": sum(used.values()),
                 "per_section": per_section,
                 "sections_below_minimum": [s["section"] for s in per_section
                                            if s["unique_citations"] < min_per_section and s["words"] > 150],
                 "uncited_runs": runs}
    if bib_path and bib_path.is_file():
        bib = parse_bib(bib_path.read_text(encoding="utf-8", errors="replace"))
        res["bib_entries"] = len(bib)
        res["cited_not_in_bib"] = sorted(k for k in used if k not in bib)
        res["in_bib_never_cited"] = sorted(k for k in bib if k not in used)
        years = [int(bib[k]["year"]) for k in used if k in bib and re.fullmatch(r"\d{4}", bib[k].get("year", ""))]
        if years:
            recent = sum(1 for y in years if as_of - y < recent_years)
            res["recent_share"] = round(recent / len(years), 2)
            res["recent_window"] = f"last {recent_years} years up to {as_of}"
            res["year_histogram"] = dict(sorted(Counter(years).items()))
        first_authors = Counter()
        for k in used:
            a = bib.get(k, {}).get("author", "")
            if a:
                first_authors[re.split(r"\s+and\s+", a)[0].split(",")[0].strip()] += used[k]
        tot = sum(first_authors.values()) or 1
        res["top_first_authors"] = [{"author": a, "share": round(n / tot, 2)} for a, n in first_authors.most_common(3)]
        res["most_cited_key"] = used.most_common(1)[0] if used else None
        titles = Counter(re.sub(r"\W+", "", v.get("title", "").lower()) for v in bib.values() if v.get("title"))
        res["duplicate_titles"] = [t[:50] for t, n in titles.items() if n > 1 and t]
        missing = []
        for k, v in bib.items():
            req = REQUIRED.get(v["_type"], ())
            gone = [f for f in req if not v.get(f)]
            if gone:
                missing.append({"key": k, "missing": gone})
        res["entries_missing_fields"] = missing
    else:
        res["note"] = "no .bib read; pass --bib to check keys, recency and metadata"
    return res


def find_main(project: Path, name: str | None) -> Path | None:
    if name:
        p = project / name
        return p if p.is_file() else None
    for p in sorted(project.glob("*.tex")):
        t = strip_comments(p.read_text(encoding="utf-8", errors="replace"))
        if "\\documentclass" in t and "\\begin{document}" in t:
            return p
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project-dir", default=".")
    ap.add_argument("--main")
    ap.add_argument("--bib")
    ap.add_argument("--recent-years", type=int, default=3)
    ap.add_argument("--as-of", type=int, default=date.today().year)
    ap.add_argument("--min-per-section", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    project = Path(args.project_dir).resolve()
    m = find_main(project, args.main)
    if m is None:
        print(f"error: no main .tex found in {project}", file=sys.stderr)
        return 2
    bib = Path(args.bib) if args.bib else next(iter(sorted(project.glob("*.bib"))), None)
    if bib and not bib.is_absolute():
        bib = project / bib
    res = analyze(m, bib, args.recent_years, args.as_of, args.min_per_section)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    print(f"{res['main']}: {res['unique_cited']} unique keys cited, {res['total_cites']} citations")
    for s in res["per_section"]:
        flag = "  <-- below minimum" if s["section"] in res["sections_below_minimum"] else ""
        print(f"  {s['section']}: {s['unique_citations']} unique, {s['words']} words{flag}")
    if "bib_entries" in res:
        print(f"bib entries: {res['bib_entries']}")
        print(f"cited but not in bib ({len(res['cited_not_in_bib'])}): {', '.join(res['cited_not_in_bib'][:15])}")
        print(f"in bib but never cited ({len(res['in_bib_never_cited'])}): {', '.join(res['in_bib_never_cited'][:15])}")
        if "recent_share" in res:
            print(f"recent share ({res['recent_window']}): {res['recent_share']:.0%}")
        print("top first authors by citation share: " + ", ".join(f"{a['author']} {a['share']:.0%}" for a in res["top_first_authors"]))
        if res["duplicate_titles"]:
            print(f"duplicate titles: {res['duplicate_titles']}")
        for e in res["entries_missing_fields"][:10]:
            print(f"entry {e['key']} missing {', '.join(e['missing'])}")
    else:
        print(res["note"])
    print(f"runs of 3+ sentences without a citation: {len(res['uncited_runs'])}")
    for r in res["uncited_runs"][:8]:
        print(f"  block {r['block']}: {r['snippet']} ...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
