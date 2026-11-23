#!/usr/bin/env python3
"""Validate a simulated-review concern ledger.

Python 3.9+, standard library only. Enforces the evidence-anchoring rules of the
review-simulator skill so that a concern without a verifiable anchor cannot enter a
report. Rules come from three open-source projects (all read under their licenses):
nature-skills nature-reviewer (concern ids, claim/evidence pointers, blocking only on
major, no quota; Apache-2.0), paperjury (verbatim evidence quote must exist in the
manuscript, one-line summary; MIT), and Great-AAAI-Writing-Skills review simulator
(MIT).

Ledger JSON: {"concerns": [ {...}, ... ]}. Fields per concern:
  id              R1-M1 (major) or R1-m1 (minor): reviewer number, M/m, counter
  severity        major | minor
  blocking        true|false (true only for major)
  axis            one of AXES
  claim_pointer   faithful paraphrase of the challenged claim
  evidence_pointer section/figure/table, or the literal "location not provided"
  evidence_status located | location_missing | not_assessable
  evidence_quote  optional verbatim text; if given and --manuscript is passed it must occur there
  concern         what is wrong
  resolution_test what would close it
  raised_by       list of reviewer ids that raised it independently (after merge)
  status          open | answered | closed | dropped (dropped needs drop_reason)

Usage: python ledger_check.py ledger.json [--manuscript paper.tex|paper.md]
Exit 0 clean, 1 violations, 2 usage or parse error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

AXES = {
    "novelty-significance", "mechanism-evidence", "experimental-design", "statistical-rigor",
    "reproducibility", "clinical-validity", "ethical-governance", "data-resource-quality",
    "figures-and-tables", "writing-clarity", "claim-moderation", "causal-vs-correlative",
}
ID_RE = re.compile(r"^R(\d+)-([Mm])(\d+)$")
STATUSES = {"open", "answered", "closed", "dropped"}
EVIDENCE_STATUS = {"located", "location_missing", "not_assessable"}
NO_LOC = "location not provided"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def check(ledger: dict, manuscript_text: str | None) -> list[str]:
    errs: list[str] = []
    rows = ledger.get("concerns")
    if not isinstance(rows, list):
        return ["top level must contain a 'concerns' list"]
    seen: set[str] = set()
    haystack = norm(manuscript_text) if manuscript_text is not None else None
    for i, c in enumerate(rows):
        tag = c.get("id", f"#{i}")
        m = ID_RE.match(str(c.get("id", "")))
        if not m:
            errs.append(f"{tag}: id must look like R1-M1 or R1-m1")
        elif tag in seen:
            errs.append(f"{tag}: duplicate id")
        seen.add(str(tag))
        sev = c.get("severity")
        if sev not in ("major", "minor"):
            errs.append(f"{tag}: severity must be major or minor")
        if m:
            if (m.group(2) == "M") != (sev == "major"):
                errs.append(f"{tag}: id case must match severity (M major, m minor)")
        if c.get("blocking") and sev != "major":
            errs.append(f"{tag}: only a major concern may be blocking")
        if sev == "major" and not isinstance(c.get("blocking"), bool):
            errs.append(f"{tag}: major concern must state blocking true or false")
        if c.get("axis") not in AXES:
            errs.append(f"{tag}: axis must be one of the 12 taxonomy axes")
        for f in ("claim_pointer", "concern", "resolution_test"):
            if not str(c.get(f, "")).strip():
                errs.append(f"{tag}: missing {f}")
        ev = str(c.get("evidence_pointer", "")).strip()
        es = c.get("evidence_status")
        if not ev:
            errs.append(f"{tag}: evidence_pointer required (use '{NO_LOC}' if unknown)")
        if es not in EVIDENCE_STATUS:
            errs.append(f"{tag}: evidence_status must be one of {sorted(EVIDENCE_STATUS)}")
        if es == "located" and ev == NO_LOC:
            errs.append(f"{tag}: evidence_status located contradicts '{NO_LOC}'")
        if es in ("location_missing", "not_assessable") and ev != NO_LOC and es == "location_missing":
            errs.append(f"{tag}: location_missing must use the literal '{NO_LOC}'")
        if es == "not_assessable" and sev == "major" and c.get("blocking"):
            errs.append(f"{tag}: a not_assessable item cannot be a blocking major; absent material is not a flaw")
        q = c.get("evidence_quote")
        if q and haystack is not None and norm(q) not in haystack:
            errs.append(f"{tag}: evidence_quote not found verbatim in the manuscript (possible fabricated anchor)")
        if c.get("status") not in STATUSES:
            errs.append(f"{tag}: status must be one of {sorted(STATUSES)}")
        if c.get("status") == "dropped" and not str(c.get("drop_reason", "")).strip():
            errs.append(f"{tag}: dropped concerns must carry drop_reason; drops are never silent")
        rb = c.get("raised_by")
        if rb is not None and (not isinstance(rb, list) or not rb):
            errs.append(f"{tag}: raised_by must be a non-empty list when present")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Validate a review concern ledger")
    ap.add_argument("ledger", type=Path)
    ap.add_argument("--manuscript", type=Path, help="verify evidence_quote values verbatim against this file")
    args = ap.parse_args(argv)
    try:
        ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
        text = args.manuscript.read_text(encoding="utf-8", errors="replace") if args.manuscript else None
    except (OSError, json.JSONDecodeError) as e:
        print(f"ledger_check: {e}", file=sys.stderr)
        return 2
    errs = check(ledger, text)
    for e in errs:
        print(e)
    n = len(ledger.get("concerns", [])) if isinstance(ledger, dict) else 0
    print(f"ledger_check: {n} concern(s), {len(errs)} violation(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
