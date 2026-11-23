#!/usr/bin/env python3
# Adapted from appautomaton/latex-arxiv-SKILL (arxiv-paper-writer/scripts/create_paper_plan.py and
# validate_paper_issues.py), MIT License, Copyright (c) 2026 appautomaton. The gated plan/issues
# idea and the issues CSV schema derive from that project; this file is a standalone rewrite that
# is template-agnostic and adds taxonomy and screening-log scaffolding.
"""Scaffold and validate the working files of a survey paper. Standard library only.

  python survey_scaffold.py init --topic "TEXT" --out DIR [--slug NAME]
      creates DIR/plan.md, DIR/notes/literature-notes.md, DIR/notes/screening-log.csv
      (never overwrites an existing file; reports what it skipped)
  python survey_scaffold.py issues --out DIR [--sections "Intro,Taxonomy,..."]
      creates DIR/issues.csv, refusing if the kickoff gate in plan.md is unchecked
  python survey_scaffold.py validate DIR/issues.csv [--strict]
      checks header, statuses, phases, numeric fields

Exit 0 ok, 1 validation or gate failure, 2 bad arguments.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import date
from pathlib import Path

COLUMNS = ["ID", "Phase", "Title", "Description", "Target_Citations", "Visualization",
           "Acceptance", "Status", "Verified_Citations", "Notes"]
STATUS = {"TODO", "DOING", "DONE", "SKIP"}
PHASES = {"Research", "Writing", "Refinement", "QA"}
GATE = "- [x] Author confirmed scope, taxonomy and outline in chat"

PLAN = """# Survey plan: {topic}

## Goal
- A survey of {topic}, organized by a taxonomy the author has approved.
- Every citation verified before it enters the bibliography.

## Kickoff gate (no section prose before this is checked and issues.csv exists)
- [ ] Author confirmed scope, taxonomy and outline in chat
- Venue and template: TBD (template-agnostic; follow the venue's own kit)
- Target length: TBD (main text, references excluded)
- As-of date: {today} (literature after this date is out of scope unless the author moves it)

## Scope
- In scope:
- Out of scope:
- Time window:
- Inclusion rule (one sentence a stranger could apply):
- Exclusion rule:

## Contribution claim (what this survey adds beyond the surveys already published)
- Existing surveys found (cite after verification):
- Gap this survey fills:

## Research questions
1. RQ1:
2. RQ2:

## Taxonomy (axes and categories; each paper lands in one cell or is explicitly cross-listed)
| Axis | Categories | Why this axis |
|---|---|---|
| | | |

## Outline
1. Introduction
2. Background and scope
3. Taxonomy overview
4. Category sections (one per top-level category)
5. Comparison and analysis
6. Open problems
7. Conclusion

## Visual plan (type, placement, source of content)
| Content | Visual | Section |
|---|---|---|
| | | |

## Clarification Q&A (record answers)
| Question | Answer |
|---|---|
| Venue and page limit? | TBD |
| Must-cover subtopics? | TBD |
| Must-cite works? | TBD |
| Language and citation style? | TBD |

## Search record
- Databases and queries (date, string, hits, kept):
"""

NOTES = """# Literature notes: {topic}

One entry per cited paper. Aim for 3 to 6 bullets. Mark TODO and do not lean on a
paper for strong claims when its full text or metadata could not be verified.

### <citationKey> | <short title> (<year>)
- Source URL or DOI:
- Verified against source page: yes / no (date)
- One-sentence contribution:
- Category in the taxonomy:
- Why it is cited (section and claim):
- Evidence (dataset, metric, number, setting):
- Limitations stated by the authors:
- Notes:

## Entries
"""

SCREEN = "key,title,year,source,decision,reason,category\n"


def write_new(path: Path, content: str, created: list[str], skipped: list[str]) -> None:
    if path.exists():
        skipped.append(str(path))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    created.append(str(path))


def cmd_init(args) -> int:
    out = Path(args.out)
    created: list[str] = []
    skipped: list[str] = []
    write_new(out / "plan.md", PLAN.format(topic=args.topic, today=date.today().isoformat()), created, skipped)
    write_new(out / "notes" / "literature-notes.md", NOTES.format(topic=args.topic), created, skipped)
    write_new(out / "notes" / "screening-log.csv", SCREEN, created, skipped)
    for c in created:
        print(f"created {c}")
    for s in skipped:
        print(f"skipped (exists) {s}")
    print("STOP: share plan.md with the author; tick the kickoff gate only after they confirm.")
    return 0


def issue_rows(sections: list[str]) -> list[list[str]]:
    rows = [
        ["R1", "Research", "Search and screening", "Run the frozen queries, log every decision in notes/screening-log.csv", "0", "N/A", "Screening log complete; inclusion rule applied", "TODO", "0", ""],
        ["R2", "Research", "Taxonomy freeze", "Place each kept paper in one taxonomy cell; test the axes for MECE", "0", "Classification tree", "Every kept paper placed; axes approved by author", "TODO", "0", ""],
    ]
    for i, s in enumerate(sections, 1):
        rows.append([f"W{i}", "Writing", s, f"Draft section '{s}' from verified notes only", "8", "TBD", "Claims traced to notes; no unverified citation", "TODO", "0", ""])
    rows += [
        ["RF1", "Refinement", "Rhythm and language pass", "After all W rows are DONE; citations preserved", "0", "N/A", "Edits verified with latex-toolkit verify_edit", "TODO", "0", "Run only after all writing issues are DONE"],
        ["Q1", "QA", "Citation audit", "Run citation-checker on the bibliography", "0", "N/A", "No unverified or orphaned entries", "TODO", "0", ""],
        ["Q2", "QA", "Coverage and balance check", "Run scripts/survey_check.py and the quality report", "0", "N/A", "No gate failures left open", "TODO", "0", ""],
        ["Q3", "QA", "Build", "Compile with latex-toolkit", "0", "N/A", "Clean build", "TODO", "0", ""],
    ]
    return rows


def cmd_issues(args) -> int:
    out = Path(args.out)
    plan = out / "plan.md"
    if not plan.is_file() or GATE not in plan.read_text(encoding="utf-8"):
        print(f"error: kickoff gate not confirmed in {plan}. Ask the author, then tick the box.", file=sys.stderr)
        return 1
    target = out / "issues.csv"
    if target.exists():
        print(f"error: {target} exists; edit it directly or delete it first", file=sys.stderr)
        return 1
    sections = [s.strip() for s in args.sections.split(",") if s.strip()] or [
        "Introduction", "Background and scope", "Taxonomy overview", "Category sections",
        "Comparison and analysis", "Open problems", "Conclusion"]
    with target.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        w.writerows(issue_rows(sections))
    print(f"created {target}")
    return 0


def validate(path: Path, strict: bool) -> tuple[list[str], list[str]]:
    errors, warns = [], []
    if not path.is_file():
        return [f"file not found: {path}"], warns
    with path.open(newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.reader(fh) if any(c.strip() for c in r)]
    if not rows:
        return ["csv is empty"], warns
    if rows[0] != COLUMNS:
        return ["invalid header; expected " + ",".join(COLUMNS)], warns
    seen = set()
    for n, r in enumerate(rows[1:], 2):
        if len(r) != len(COLUMNS):
            errors.append(f"row {n}: {len(r)} columns, expected {len(COLUMNS)}")
            continue
        d = dict(zip(COLUMNS, r))
        if d["ID"] in seen:
            errors.append(f"row {n}: duplicate ID {d['ID']}")
        seen.add(d["ID"])
        if d["Phase"] not in PHASES:
            errors.append(f"row {n}: phase {d['Phase']!r} not in {sorted(PHASES)}")
        if d["Status"] not in STATUS:
            errors.append(f"row {n}: status {d['Status']!r} not in {sorted(STATUS)}")
        for col in ("Target_Citations", "Verified_Citations"):
            if not re.fullmatch(r"\d+", d[col]):
                errors.append(f"row {n}: {col} must be an integer")
        if d["Status"] == "SKIP" and not d["Notes"].strip():
            errors.append(f"row {n}: SKIP needs a reason in Notes")
        if d["Status"] == "DONE" and d["Phase"] == "Writing" and re.fullmatch(r"\d+", d["Verified_Citations"]) \
                and re.fullmatch(r"\d+", d["Target_Citations"]) and int(d["Verified_Citations"]) < int(d["Target_Citations"]):
            warns.append(f"row {n}: DONE with {d['Verified_Citations']} verified citations, target {d['Target_Citations']}")
        if d["Phase"] == "Refinement" and d["Status"] != "TODO":
            writing = [x for x in rows[1:] if len(x) == len(COLUMNS) and x[1] == "Writing" and x[7] not in ("DONE", "SKIP")]
            if writing:
                warns.append(f"row {n}: refinement started while writing rows are open")
    return errors, warns


def cmd_validate(args) -> int:
    errors, warns = validate(Path(args.file), args.strict)
    for w in warns:
        print(f"warning: {w}", file=sys.stderr)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors or (args.strict and warns):
        return 1
    print("issues.csv ok")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("init")
    a.add_argument("--topic", required=True)
    a.add_argument("--out", required=True)
    a.set_defaults(fn=cmd_init)
    b = sub.add_parser("issues")
    b.add_argument("--out", required=True)
    b.add_argument("--sections", default="")
    b.set_defaults(fn=cmd_issues)
    c = sub.add_parser("validate")
    c.add_argument("file")
    c.add_argument("--strict", action="store_true")
    c.set_defaults(fn=cmd_validate)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
