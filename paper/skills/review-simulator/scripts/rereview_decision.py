#!/usr/bin/env python3
"""Derive a re-review decision from item verdicts against a first-round concern ledger.

Python 3.9+, standard library only. Implements the decision table in
references/re-review.md (section 7). Verdicts are judgements made by the reviewer; this
script validates their shape, checks them against the ledger and the revised manuscript,
and applies the table mechanically so the decision is reproducible.

Verdicts JSON:
{
  "items": [
    {"id": "R1-M1", "verdict": "FULLY_ADDRESSED|PARTIALLY_ADDRESSED|NOT_ADDRESSED|MADE_WORSE|CANNOT_VERIFY",
     "residual_class": "must_fix|should_fix|consider",     # only for PARTIALLY_ADDRESSED
     "evidence_pointer": "Sec 4.2, Table 3",
     "evidence_quote": "verbatim text from the revised manuscript"}   # optional
  ],
  "new_issues": [
    {"id": "N1", "attribution": "regression|previously_missed|indeterminate",
     "severity": "major|minor", "blocking": false,
     "evidence_pointer": "...", "evidence_quote": "...", "nearest_item": "R1-M2",
     "non_match_reason": "..."}
  ],
  "escalations": [ {"id": "E1", "floor": "minor_revision|major_revision",
                    "original_anchor": "...", "why_round1_missed_it": "..."} ]
}

Obligation class comes from the ledger: blocking major -> must_fix, non-blocking major
-> should_fix, minor -> consider.

Usage: python rereview_decision.py verdicts.json --ledger ledger.json [--manuscript revised.md]
Exit 0 decision derived, 1 violations, 2 usage or parse error.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

VERDICTS = {"FULLY_ADDRESSED", "PARTIALLY_ADDRESSED", "NOT_ADDRESSED", "MADE_WORSE", "CANNOT_VERIFY"}
CLASSES = {"must_fix", "should_fix", "consider"}
ATTRIBUTIONS = {"regression", "previously_missed", "indeterminate"}
ORDER = {"accept": 0, "minor_revision": 1, "major_revision": 2}
NAMES = {0: "accept", 1: "minor_revision", 2: "major_revision"}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def obligation(concern: dict) -> str:
    if concern.get("severity") == "major":
        return "must_fix" if concern.get("blocking") else "should_fix"
    return "consider"


def validate(data: dict, ledger: dict, manuscript: str | None) -> tuple[list[str], dict]:
    errs: list[str] = []
    classes: dict[str, str] = {}
    for c in ledger.get("concerns", []):
        if c.get("status") != "dropped":
            classes[str(c.get("id"))] = obligation(c)
    items = data.get("items")
    if not isinstance(items, list):
        return ["top level must contain an 'items' list"], classes
    hay = norm(manuscript) if manuscript is not None else None
    seen: set[str] = set()
    for it in items:
        iid = str(it.get("id"))
        if iid not in classes:
            errs.append(f"{iid}: not a live concern id in the first-round ledger")
        if iid in seen:
            errs.append(f"{iid}: duplicate item")
        seen.add(iid)
        v = it.get("verdict")
        if v not in VERDICTS:
            errs.append(f"{iid}: verdict must be one of {sorted(VERDICTS)}")
        if v == "PARTIALLY_ADDRESSED" and it.get("residual_class") not in CLASSES:
            errs.append(f"{iid}: PARTIALLY_ADDRESSED needs residual_class in {sorted(CLASSES)}")
        if v in ("FULLY_ADDRESSED", "PARTIALLY_ADDRESSED", "MADE_WORSE") and not str(it.get("evidence_pointer", "")).strip():
            errs.append(f"{iid}: {v} needs an evidence_pointer into the revised manuscript")
        q = it.get("evidence_quote")
        if q and hay is not None and norm(q) not in hay:
            errs.append(f"{iid}: evidence_quote not found verbatim in the revised manuscript")
    missing = sorted(set(classes) - seen)
    if missing:
        errs.append(f"ledger concerns without a verdict: {', '.join(missing)}")
    for n in data.get("new_issues", []) or []:
        nid = str(n.get("id"))
        if n.get("attribution") not in ATTRIBUTIONS:
            errs.append(f"{nid}: attribution must be one of {sorted(ATTRIBUTIONS)}")
        if n.get("severity") not in ("major", "minor"):
            errs.append(f"{nid}: severity must be major or minor")
        if n.get("blocking") and n.get("severity") != "major":
            errs.append(f"{nid}: only a major new issue may be blocking")
        if not str(n.get("evidence_pointer", "")).strip():
            errs.append(f"{nid}: new issue needs an evidence_pointer")
        if not str(n.get("non_match_reason", "")).strip():
            errs.append(f"{nid}: state why it does not match a first-round item (non_match_reason)")
        q = n.get("evidence_quote")
        if q and hay is not None and norm(q) not in hay:
            errs.append(f"{nid}: evidence_quote not found verbatim in the revised manuscript")
    for e in data.get("escalations", []) or []:
        eid = str(e.get("id"))
        if e.get("floor") not in ("minor_revision", "major_revision"):
            errs.append(f"{eid}: floor must be minor_revision or major_revision")
        if not str(e.get("original_anchor", "")).strip() or not str(e.get("why_round1_missed_it", "")).strip():
            errs.append(f"{eid}: an escalation needs original_anchor and why_round1_missed_it")
    return errs, classes


def derive(data: dict, classes: dict[str, str]) -> dict:
    items = data["items"]
    cls = {str(i["id"]): classes[str(i["id"])] for i in items}
    must = [i for i in items if cls[str(i["id"])] == "must_fix"]
    should = [i for i in items if cls[str(i["id"])] == "should_fix"]
    regs = [n for n in data.get("new_issues", []) or [] if n.get("attribution") == "regression"]
    v = lambda i: i["verdict"]  # noqa: E731

    n_bad = sum(1 for i in must if v(i) in ("NOT_ADDRESSED", "MADE_WORSE"))
    addressed = sum(1 for i in should if v(i) in ("FULLY_ADDRESSED", "PARTIALLY_ADDRESSED"))
    rate = 1.0 if not should else addressed / len(should)
    reject_rec = False

    if any(v(i) == "MADE_WORSE" for i in must) or any(n.get("blocking") for n in regs):
        base, rule, reject_rec = 2, "B1", True
    elif must and n_bad >= math.ceil(len(must) / 2):
        base, rule, reject_rec = 2, "B2", True
    elif any(v(i) in ("NOT_ADDRESSED", "CANNOT_VERIFY") for i in must) or any(
        n.get("severity") == "major" for n in regs
    ):
        base, rule = 2, "B3"
    elif any(v(i) == "PARTIALLY_ADDRESSED" and i.get("residual_class") == "must_fix" for i in items):
        base, rule = 2, "B4"
    elif (
        any(v(i) == "PARTIALLY_ADDRESSED" for i in must)
        or rate < 0.8
        or any(v(i) == "MADE_WORSE" for i in should)
        or any(n.get("severity") == "minor" for n in regs)
    ):
        base, rule = 1, "B5"
    else:
        base, rule = 0, "B6"

    floor = max([ORDER[e["floor"]] for e in data.get("escalations", []) or []], default=0)
    final = max(base, floor)
    return {
        "decision": NAMES[final],
        "rule": rule if final == base else f"{rule}+escalation floor",
        "reject_recommended": reject_rec,
        "should_fix_addressed_rate": round(rate, 3),
        "must_fix": len(must),
        "should_fix": len(should),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Derive a re-review decision from item verdicts")
    ap.add_argument("verdicts", type=Path)
    ap.add_argument("--ledger", type=Path, required=True)
    ap.add_argument("--manuscript", type=Path, help="revised manuscript, to verify evidence_quote values")
    args = ap.parse_args(argv)
    try:
        data = json.loads(args.verdicts.read_text(encoding="utf-8"))
        ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
        text = args.manuscript.read_text(encoding="utf-8", errors="replace") if args.manuscript else None
    except (OSError, json.JSONDecodeError) as e:
        print(f"rereview_decision: {e}", file=sys.stderr)
        return 2
    errs, classes = validate(data, ledger, text)
    if errs:
        for e in errs:
            print(e)
        print(f"rereview_decision: {len(errs)} violation(s); no decision derived")
        return 1
    res = derive(data, classes)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
