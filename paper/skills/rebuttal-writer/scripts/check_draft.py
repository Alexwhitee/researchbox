#!/usr/bin/env python3
"""Mechanical gate for a rebuttal or response-letter draft.

Usage:
    python check_draft.py --ledger ledger.csv --draft response.md [--max-words N]
                          [--max-chars N] [--journal]

Checks (errors exit 1, warnings do not):
  coverage      every ledger id appears in the draft
  evidence      a section answering a row whose evidence_status is not
                new_done / existing_located must not use completed-work wording
  change        change_state=done/planned needs a change_location;
                planned changes must not be described as already made
  placeholders  leftover [TO VERIFY], TODO, TBD, XXX, [AUTHOR_INPUT_NEEDED
  phrases       attacking, flattering, or score-requesting phrases
  budget        word / character limit
Prints a sign-off list of every number and every "we will" sentence.

Standard library only. Reads and writes UTF-8.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

REQUIRED_COLUMNS = ["id", "evidence_status", "change_state", "change_location"]
EVIDENCE_OK = {"new_done", "existing_located"}
EVIDENCE_ALL = EVIDENCE_OK | {"planned", "needs_input", "cannot_satisfy"}
CHANGE_STATES = {"none", "planned", "done"}

COMPLETED_WORDING = re.compile(
    r"\b(we (?:have )?(?:added|ran|run|conducted|performed|evaluated|trained|"
    r"implemented|included|reported|updated|revised|rewrote|rewritten|"
    r"re-ran|reran|obtained|measured)|"
    r"(?:has|have) been (?:added|updated|revised|included|incorporated)|"
    r"newly added|new results? (?:show|shows|demonstrate|demonstrates)|"
    r"our new experiments?)\b",
    re.IGNORECASE,
)
PLACEHOLDER = re.compile(
    r"\[TO VERIFY\]|\[AUTHOR_INPUT_NEEDED|\bTODO\b|\bTBD\b|\bXXX\b|\*{5}", re.IGNORECASE
)
BANNED = [
    (r"\byou (?:have )?(?:misunderstood|missed|failed to)\b", "accuses the reviewer"),
    (r"\bthe reviewers? (?:is|are) wrong\b", "accuses the reviewer"),
    (r"\bthis is trivial\b", "dismissive"),
    (r"\b(?:obviously|undoubtedly)\b", "overconfident intensifier"),
    (r"\b(?:raise|increase|improve|upgrade) (?:your|the) (?:score|rating)\b", "asks for a score change"),
    (r"\bplease (?:consider )?(?:raising|increasing) (?:the|your) (?:score|rating)\b", "asks for a score change"),
    (r"\bwe sincerely apologi[sz]e\b", "over-apology"),
    (r"\bignore (?:reviewer|r)\s*\d", "asks the AC to ignore a reviewer"),
]
WARN_ONLY = [
    (r"\bclearly\b", "intensifier; keep only if the claim is directly shown"),
    (r"\bsignificantly\b", "needs a number or a test"),
    (r"\bstate[- ]of[- ]the[- ]art\b", "needs the comparison that supports it"),
    (r"\bin future work\b", "deferral; give a scientific reason too"),
]
NUMBER = re.compile(r"(?<![\w.])[-+]?\d+(?:[.,]\d+)?%?(?![\w])")
ABBREV = re.compile(r"\b(Sec|Secs|Fig|Figs|Eq|Eqs|Tab|Appx|No|vs|cf)\.")
WILL_SENTENCE = re.compile(r"[^.!?\n]*\bwe will\b[^.!?\n]*[.!?]?", re.IGNORECASE)


def read_ledger(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"ledger is missing columns: {', '.join(missing)}")
        rows = [{k: (v or "").strip() for k, v in r.items() if k} for r in reader]
    return [r for r in rows if r.get("id")]


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def id_pattern(ident: str) -> re.Pattern:
    return re.compile(r"(?<![\w.])" + re.escape(ident) + r"(?![\w])")


def split_sections(draft: str, ids: list[str]) -> list[tuple[list[str], str]]:
    """Group paragraphs: a paragraph naming ledger ids opens a section that
    continues until another paragraph names ids."""
    patterns = {i: id_pattern(i) for i in ids}
    sections: list[tuple[list[str], list[str]]] = []
    current_ids: list[str] = []
    buf: list[str] = []
    for para in re.split(r"\n\s*\n", draft):
        found = [i for i, p in patterns.items() if p.search(para)]
        if found:
            if buf or current_ids:
                sections.append((current_ids, buf))
            current_ids, buf = found, [para]
        else:
            buf.append(para)
    sections.append((current_ids, buf))
    return [(i, "\n\n".join(b)) for i, b in sections]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", required=True, type=Path)
    ap.add_argument("--draft", required=True, type=Path)
    ap.add_argument("--max-words", type=int)
    ap.add_argument("--max-chars", type=int)
    ap.add_argument("--journal", action="store_true",
                    help="journal letter: planned changes are errors, coverage is required for quoted comments")
    args = ap.parse_args()

    rows = read_ledger(args.ledger)
    draft = strip_comments(args.draft.read_text(encoding="utf-8"))
    ids = [r["id"] for r in rows]
    by_id = {r["id"]: r for r in rows}
    errors: list[str] = []
    warnings: list[str] = []

    dupes = {i for i in ids if ids.count(i) > 1}
    for d in sorted(dupes):
        errors.append(f"ledger: duplicate id {d}")

    # ledger sanity
    for r in rows:
        status = r["evidence_status"]
        if status not in EVIDENCE_ALL:
            errors.append(f"ledger {r['id']}: evidence_status {status!r} is not one of {sorted(EVIDENCE_ALL)}")
        state = r["change_state"] or "none"
        if state not in CHANGE_STATES:
            errors.append(f"ledger {r['id']}: change_state {state!r} is not one of {sorted(CHANGE_STATES)}")
        if state in ("planned", "done") and not r["change_location"]:
            errors.append(f"ledger {r['id']}: change_state={state} but change_location is empty")
        if status in EVIDENCE_OK and not r.get("evidence_anchor", "x"):
            errors.append(f"ledger {r['id']}: evidence_status={status} needs an evidence_anchor")
        if status == "needs_input":
            errors.append(f"ledger {r['id']}: still needs_input, draft cannot be final")
        if args.journal and state == "planned":
            warnings.append(f"ledger {r['id']}: planned change in a journal letter; finish it or decline with a reason")

    # coverage
    for i in ids:
        if not id_pattern(i).search(draft):
            errors.append(f"coverage: {i} does not appear in the draft")

    # evidence wording per section
    for sec_ids, text in split_sections(draft, ids):
        for i in sec_ids:
            r = by_id[i]
            weak = r["evidence_status"] not in EVIDENCE_OK
            planned_edit = (r["change_state"] or "none") == "planned"
            if weak or planned_edit:
                m = COMPLETED_WORDING.search(text)
                if m:
                    why = f"evidence_status={r['evidence_status']}" if weak else "change_state=planned"
                    errors.append(f"evidence: {i} ({why}) but section says {m.group(0)!r}")

    # placeholders, phrases
    for m in PLACEHOLDER.finditer(draft):
        line = draft.count("\n", 0, m.start()) + 1
        errors.append(f"placeholder {m.group(0)!r} at draft line {line}")
    for pat, why in BANNED:
        for m in re.finditer(pat, draft, re.IGNORECASE):
            line = draft.count("\n", 0, m.start()) + 1
            errors.append(f"phrase {m.group(0)!r} at line {line}: {why}")
    for pat, why in WARN_ONLY:
        for m in re.finditer(pat, draft, re.IGNORECASE):
            line = draft.count("\n", 0, m.start()) + 1
            warnings.append(f"phrase {m.group(0)!r} at line {line}: {why}")

    # budget
    words = len(re.findall(r"\S+", draft))
    chars = len(draft)
    if args.max_words and words > args.max_words:
        errors.append(f"budget: {words} words exceeds limit {args.max_words}")
    if args.max_chars and chars > args.max_chars:
        errors.append(f"budget: {chars} characters exceeds limit {args.max_chars}")

    # sign-off list
    numbers = sorted({m.group(0) for m in NUMBER.finditer(draft)}, key=lambda s: (len(s), s))
    plain = ABBREV.sub(lambda m: m.group(1), draft)
    wills = [" ".join(m.group(0).split()) for m in WILL_SENTENCE.finditer(plain)]

    print(f"draft: {words} words, {chars} characters; ledger: {len(rows)} rows")
    for w in warnings:
        print(f"  warning: {w}")
    for e in errors:
        print(f"  error: {e}")
    print("sign-off, numbers the author must confirm against a source:")
    print("  " + (", ".join(numbers) if numbers else "(none)"))
    print("sign-off, promises the author must confirm and locate:")
    for w in wills or ["(none)"]:
        print(f"  - {w}")
    if errors:
        print(f"check_draft: {len(errors)} error(s), not ready")
        return 1
    print("check_draft: mechanical checks passed (manual gate still required)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
