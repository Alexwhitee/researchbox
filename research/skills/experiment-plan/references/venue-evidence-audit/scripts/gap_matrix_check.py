#!/usr/bin/env python3
"""Validate a venue evidence-gap matrix (standard library only).

  python gap_matrix_check.py validate GAPS.csv --papers PAPERS.csv [--min-papers 5] [--max-papers 10]
  python gap_matrix_check.py summary  GAPS.csv

validate checks structure and the prioritization rules from references/gap-matrix.md. It cannot judge
whether a gap is real; it refuses a matrix that breaks the rules the audit promises (small dated sample,
claim relevance dominates venue commonality, no unjustified rows).

Exit codes: 0 clean, 1 findings, 2 usage or file error.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

LEVEL = {"HIGH", "MEDIUM", "LOW"}
STATUS = {"COMPLETE", "PARTIAL", "MISSING"}
REC = {"P1", "P2", "P3", "SKIP"}
READ = {"full-text", "abstract-only", "partial"}
GAP_COLS = [
    "evidence_type", "claim_ids", "current_status", "venue_commonality", "claim_relevance", "reviewer_risk",
    "expected_information_gain", "estimated_cost", "recommendation", "reason",
]
PAPER_COLS = ["paper_id", "title", "venue_year", "source", "search_date", "relevance", "chosen_because", "read_scope"]
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def read_csv(path: Path, cols):
    if not path.is_file():
        print(f"error: no such file: {path}", file=sys.stderr)
        raise SystemExit(2)
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print(f"error: {path} has no rows", file=sys.stderr)
        raise SystemExit(2)
    missing = [c for c in cols if c not in rows[0]]
    if missing:
        print(f"error: {path} lacks columns {missing}", file=sys.stderr)
        raise SystemExit(2)
    return rows


def check_papers(rows, lo, hi):
    errs = []
    if len(rows) < lo:
        errs.append(f"papers: {len(rows)} reviewed, need at least {lo}")
    if len(rows) > hi:
        errs.append(f"papers: {len(rows)} reviewed; stop at about {hi}, this is not a systematic review")
    ids = set()
    for i, r in enumerate(rows, 2):
        pid = (r.get("paper_id") or "").strip() or f"line{i}"
        if pid in ids:
            errs.append(f"papers {pid}: duplicate paper_id")
        ids.add(pid)
        if (r.get("relevance") or "").strip() not in LEVEL:
            errs.append(f"papers {pid}: relevance must be HIGH, MEDIUM or LOW")
        if not ISO.match((r.get("search_date") or "").strip()):
            errs.append(f"papers {pid}: search_date must be YYYY-MM-DD")
        if (r.get("read_scope") or "").strip() not in READ:
            errs.append(f"papers {pid}: read_scope must be one of {sorted(READ)}")
        for c in ("title", "source", "venue_year", "chosen_because"):
            if not (r.get(c) or "").strip():
                errs.append(f"papers {pid}: empty {c}")
    return errs


def check_gaps(rows):
    errs = []
    for i, r in enumerate(rows, 2):
        et = (r.get("evidence_type") or "").strip() or f"line{i}"
        for c, allowed in (("current_status", STATUS), ("venue_commonality", LEVEL), ("claim_relevance", LEVEL),
                           ("reviewer_risk", LEVEL), ("expected_information_gain", LEVEL),
                           ("estimated_cost", LEVEL), ("recommendation", REC)):
            v = (r.get(c) or "").strip()
            if v not in allowed:
                errs.append(f"gap {et}: {c} {v!r} must be one of {sorted(allowed)}")
        if not (r.get("reason") or "").strip():
            errs.append(f"gap {et}: empty reason")
        rec = (r.get("recommendation") or "").strip()
        rel = (r.get("claim_relevance") or "").strip()
        risk = (r.get("reviewer_risk") or "").strip()
        status = (r.get("current_status") or "").strip()
        claims = [c for c in re.split(r"[;,]", r.get("claim_ids") or "") if c.strip()]
        if status == "COMPLETE" and rec != "SKIP":
            errs.append(f"gap {et}: already COMPLETE, recommendation must be SKIP")
        if rel == "LOW" and rec in ("P1", "P2"):
            errs.append(f"gap {et}: LOW claim relevance cannot be {rec}; claim relevance dominates venue commonality")
        if not claims and rec in ("P1", "P2"):
            errs.append(f"gap {et}: no claim_ids but recommended {rec}; a claim-irrelevant gap is P3 or SKIP")
        if rec == "P1" and not (rel == "HIGH" or risk == "HIGH"):
            errs.append(f"gap {et}: P1 needs HIGH claim relevance or HIGH reviewer risk")
        if (r.get("estimated_cost") or "").strip() == "HIGH" and (r.get("expected_information_gain") or "").strip() == "LOW" \
                and rec in ("P1", "P2"):
            errs.append(f"gap {et}: HIGH cost with LOW information gain should be P3 or SKIP")
    return errs


def cmd_validate(args) -> int:
    gaps = read_csv(Path(args.gaps), GAP_COLS)
    errs = check_gaps(gaps)
    if args.papers:
        papers = read_csv(Path(args.papers), PAPER_COLS)
        errs = check_papers(papers, args.min_papers, args.max_papers) + errs
    for e in errs:
        print(f"  ERROR: {e}")
    if errs:
        print(f"validate: {len(errs)} error(s)")
        return 1
    print(f"validate: ok ({len(gaps)} gap row(s)); the audit still has to be right about what the papers show")
    return 0


def cmd_summary(args) -> int:
    gaps = read_csv(Path(args.gaps), GAP_COLS)
    order = {"P1": 0, "P2": 1, "P3": 2, "SKIP": 3}
    for r in sorted(gaps, key=lambda r: order.get(r["recommendation"].strip(), 9)):
        print(f"{r['recommendation'].strip():5} {r['evidence_type'].strip():40} cost={r['estimated_cost'].strip():6} {r['reason'].strip()}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Validate a venue evidence-gap matrix.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("gaps")
    v.add_argument("--papers", help="reviewed-papers CSV; checks sample size and dates")
    v.add_argument("--min-papers", type=int, default=5)
    v.add_argument("--max-papers", type=int, default=10)
    v.set_defaults(fn=cmd_validate)
    s = sub.add_parser("summary")
    s.add_argument("gaps")
    s.set_defaults(fn=cmd_summary)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
