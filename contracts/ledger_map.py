#!/usr/bin/env python3
"""Cross-chain claim bookkeeping (standard library only).

  ledger_map.py claims CONTRACT.md [-o claims.json]
      read the Claims table of a PAPER_CONTRACT and emit the `claims` array that
      experiment-plan's experiment_cards.json expects
  ledger_map.py gate CONTRACT.md CLAIM_LEDGER.csv
      for every contract claim, what may be written about it right now:
      open | restricted | blocked | untested
  ledger_map.py check-links MS_LEDGER.csv LINKS.csv CLAIM_LEDGER.csv
      the manuscript claim ledger (integrity-audit), the link table and the claim
      ledger (result-to-claim) agree, and no manuscript verdict exceeds its ceiling

This checks bookkeeping, not science. It cannot tell whether a sentence overstates its
evidence or whether the evidence supports the claim; those stay with integrity-audit
and result-to-claim. Contract: contracts/CLAIM_LEDGER.md

Exit codes: 0 clean, 1 findings, 2 usage or file error.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

GATE_VERSION = 3
CLAIM_COLS = ["id", "statement", "primary", "minimum_convincing_evidence", "anti_claim", "where"]
CLAIM_ID = re.compile(r"^C[1-9]\d*$")
MS_ID = re.compile(r"^C\d{3,}$")

# Static ceiling only. Managed projects can further restrict this after recomputation.
CEILING = {"open": 3, "restricted": 2, "blocked": 0, "untested": 0}
# manuscript verdicts on one ordered scale; the three below `partial` all mean "not supported"
RANK = {"supported": 3, "partial": 2, "unsupported": 0, "cannot-check": 0}
NEUTRAL = {"not-a-claim", ""}


class DataError(ValueError):
    pass


def read_csv(path: str, required: list[str]) -> list[dict]:
    p = Path(path)
    if not p.is_file():
        raise DataError(f"no such file: {path}")
    with p.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        fields = reader.fieldnames or []
        if len(set(fields)) != len(fields):
            raise DataError(f"{path}: duplicate column names")
        missing = [c for c in required if c not in fields]
        if missing:
            raise DataError(f"{path}: missing columns {', '.join(missing)}")
        rows = []
        for row in reader:
            if None in row or any(row[column] is None for column in required):
                raise DataError(f"{path}:{reader.line_num}: wrong number of CSV cells")
            rows.append(row)
        return rows


def index_ledger(path: str, required: list[str], id_pattern: re.Pattern) -> dict[str, dict]:
    rows = {}
    for row in read_csv(path, ["claim_id", *required]):
        claim_id = row["claim_id"].strip()
        if not id_pattern.fullmatch(claim_id):
            raise DataError(f"{path}: invalid claim_id {claim_id!r}")
        if claim_id in rows:
            raise DataError(f"{path}: duplicate claim_id {claim_id}")
        rows[claim_id] = row
    return rows


def split_row(line: str) -> list[str]:
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|"):
        inner = inner[:-1]
    return [c.strip() for c in inner.split("|")]


def parse_contract(path: str) -> list[dict]:
    """Rows of the table whose header is exactly CLAIM_COLS."""
    p = Path(path)
    if not p.is_file():
        raise DataError(f"no such file: {path}")
    lines = p.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.lstrip().startswith("|") and split_row(line) == CLAIM_COLS:
            rows = []
            for row in lines[i + 2:]:  # skip the |---| separator
                if not row.lstrip().startswith("|"):
                    break
                cells = split_row(row)
                if len(cells) != len(CLAIM_COLS):
                    raise DataError(f"{path}: claims row has {len(cells)} cells, expected {len(CLAIM_COLS)}: {row.strip()}")
                rows.append(dict(zip(CLAIM_COLS, cells)))
            return rows
    raise DataError(f"{path}: no claims table with header | {' | '.join(CLAIM_COLS)} |")


def is_placeholder(s: str) -> bool:
    s = s.strip()
    return not s or (s.startswith("<") and s.endswith(">"))


def validate_claims(rows: list[dict]) -> tuple[list[str], list[str]]:
    errors, warns, seen = [], [], set()
    for r in rows:
        cid = r["id"]
        if not CLAIM_ID.match(cid):
            errors.append(f"{cid or '(empty id)'}: id must look like C1, C2 (no zero padding)")
        if cid in seen:
            errors.append(f"{cid}: duplicate claim id")
        seen.add(cid)
        if is_placeholder(r["statement"]):
            errors.append(f"{cid}: statement is empty or still a template placeholder")
        if is_placeholder(r["minimum_convincing_evidence"]):
            errors.append(f"{cid}: minimum_convincing_evidence is required")
        if r["primary"].strip().lower() not in ("true", "false"):
            errors.append(f"{cid}: primary must be true or false")
        if is_placeholder(r["anti_claim"]):
            warns.append(f"{cid}: no anti_claim; name the alternative explanation to rule out")
    if not rows:
        errors.append("claims table has no rows")
    primaries = [r["id"] for r in rows if r["primary"].strip().lower() == "true"]
    if len(primaries) > 2:
        warns.append(f"{len(primaries)} primary claims; prefer at most two")
    return errors, warns


def cmd_claims(args) -> int:
    rows = parse_contract(args.contract)
    errors, warns = validate_claims(rows)
    for w in warns:
        print(f"  warning: {w}", file=sys.stderr)
    for e in errors:
        print(f"  ERROR: {e}", file=sys.stderr)
    if errors:
        print(f"claims: {len(errors)} error(s)", file=sys.stderr)
        return 1
    out = [
        {
            "id": r["id"],
            "statement": r["statement"],
            "primary": r["primary"].strip().lower() == "true",
            "minimum_convincing_evidence": r["minimum_convincing_evidence"],
            "anti_claim": "" if is_placeholder(r["anti_claim"]) else r["anti_claim"],
        }
        for r in rows
    ]
    text = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    print(f"claims: {len(out)} claim(s) ok", file=sys.stderr)
    return 0


def normalize_row(row):
    result = {key: value.strip() if isinstance(value, str) else value for key, value in row.items()}
    for key in ("confidence", "integrity_status", "eval_type", "verdict"):
        result[key] = (result.get(key) or "").lower()
    if result["verdict"] == "review_unavailable":
        result["verdict"] = "REVIEW_UNAVAILABLE"
    return result


def status_of(row: dict | None) -> tuple[str, str]:
    """(gate status, reason) for a claim ledger row."""
    if row is None:
        return "untested", "no row in the claim ledger"
    row = normalize_row(row)
    verdict = row["verdict"]
    integrity = (row.get("integrity_status") or "").strip().lower()
    key = verdict.lower()
    if key in ("yes", "partial"):
        if integrity == "warn":
            if is_placeholder(row.get("reason") or ""):
                return "blocked", "document the resolution of integrity warnings in reason"
        elif integrity != "pass":
            return "blocked", f"integrity_status is {integrity or 'missing'}"
        if row["confidence"] not in ("high", "medium"):
            return "blocked", "low confidence" if row["confidence"] == "low" else "missing or invalid confidence"
        if key == "partial" or (row.get("eval_type") or "").strip().endswith("_proxy"):
            if (is_placeholder(row.get("revision") or "") or
                    " ".join(row["revision"].split()) == " ".join((row.get("claim") or "").split())):
                return "blocked", "missing narrower revision wording: write nothing until it has one"
            return "restricted", "write only what the ledger's revision column allows"
        return "open", ""
    if key == "no":
        return "blocked", "verdict is no"
    if key == "review_unavailable":
        return "blocked", "REVIEW_UNAVAILABLE"
    return "blocked", "verdict is empty"


def gate_rows(contract_path, ledger_path):
    contract = parse_contract(contract_path)
    errors, _ = validate_claims(contract)
    if errors:
        raise DataError(f"{contract_path}: {'; '.join(errors)}")
    ledger = index_ledger(ledger_path, ["verdict", "integrity_status", "revision"], CLAIM_ID)
    rows = []
    for claim in contract:
        cid = claim["id"]
        row = ledger.get(cid)
        status, note = status_of(row)
        rows.append(dict(claim_id=cid, primary=claim["primary"].lower() == "true", status=status,
                         reason=note, revision=((row or {}).get("revision") or "").strip(),
                         integrity_status=(row or {}).get("integrity_status", "")))
    return {"scope": "static", "claims": rows, "orphans": sorted(set(ledger) - {r["claim_id"] for r in rows})}


def cmd_gate(args) -> int:
    report = gate_rows(args.contract, args.ledger)
    worst = int(any(r["status"] in ("blocked", "untested") for r in report["claims"]))
    if args.json:
        print(json.dumps(report, ensure_ascii=False))
        return worst
    print(f"{'claim':<6}{'status':<12}note")
    for row in report["claims"]:
        note = "allowed wording: " + row["revision"] if row["status"] == "restricted" else row["reason"]
        print(f"{row['claim_id']:<6}{row['status']:<12}{note}")
    for cid in report["orphans"]:
        print(f"  warning: ledger row {cid} is not a claim in the contract")
    print("gate: " + ("some claims may not enter the results text" if worst else "static checks passed; managed projects still require validated writable scope"))
    return worst


def cmd_check_links(args) -> int:
    ms = index_ledger(args.ms_ledger, ["verdict", "high_impact", "text"], MS_ID)
    links = read_csv(args.links, ["ms_claim_id", "claim_ref"])
    ledger = index_ledger(args.ledger, ["verdict", "integrity_status"], CLAIM_ID)
    errors, warns = [], []

    linked: dict[str, str] = {}
    for r in links:
        mid, ref = r["ms_claim_id"].strip(), r["claim_ref"].strip()
        if not MS_ID.match(mid):
            errors.append(f"link {mid!r}: ms_claim_id should look like C003 (integrity-audit numbering)")
        if not CLAIM_ID.match(ref):
            errors.append(f"link {mid} -> {ref!r}: claim_ref should look like C1")
        if mid in linked:
            errors.append(f"link {mid}: appears more than once")
        linked[mid] = ref
        if mid not in ms:
            errors.append(f"link {mid} -> {ref}: no such row in the manuscript ledger")
        if ref not in ledger:
            errors.append(f"link {mid} -> {ref}: no such row in the claim ledger")

    for mid, row in ms.items():
        verdict = (row["verdict"] or "").strip().lower()
        if mid not in linked:
            if row["high_impact"].strip() == "Y" and verdict not in NEUTRAL | {"cannot-check", "unsupported"}:
                warns.append(f"{mid}: high-impact sentence with verdict {verdict!r} has no link to a research claim")
            continue
        if verdict in NEUTRAL:
            continue
        if verdict not in RANK:
            errors.append(f"{mid}: unknown manuscript verdict {verdict!r}")
            continue
        status, _ = status_of(ledger.get(linked[mid]))
        crow = ledger.get(linked[mid])
        ceiling = CEILING[status]
        if RANK[verdict] > ceiling:
            names = {3: "supported", 2: "partial", 0: "unsupported or cannot-check"}
            errors.append(
                f"{mid}: manuscript verdict {verdict!r} exceeds the ceiling for {linked[mid]} "
                f"(claim ledger verdict {(crow or {}).get('verdict') or 'missing'!r}, allows at most {names[ceiling]})"
            )

    print(f"links: {len(linked)} | manuscript rows: {len(ms)} | claim ledger rows: {len(ledger)}")
    for w in warns:
        print(f"  warning: {w}")
    for e in errors:
        print(f"  ERROR: {e}")
    if errors:
        print(f"check-links: {len(errors)} error(s)")
        return 1
    print("check-links: ok")
    return 0


def cmd_impact(args) -> int:
    if not CLAIM_ID.fullmatch(args.claim):
        raise DataError("impact requires a research claim ID such as C2")
    manuscript = index_ledger(args.ms_ledger, ["file", "line", "text", "high_impact"], MS_ID)
    links = read_csv(args.links, ["ms_claim_id", "claim_ref"])
    visual = read_csv(args.visual_links, ["claim_ref", "artifact", "location"]) if args.visual_links else []
    linked = set()
    for link in links:
        mid, ref = link["ms_claim_id"].strip(), link["claim_ref"].strip()
        if mid not in manuscript or mid in linked or not CLAIM_ID.fullmatch(ref):
            raise DataError(f"invalid or duplicate manuscript link: {mid} -> {ref}")
        linked.add(mid)
        if ref == args.claim:
            row = manuscript[mid]
            print(f"manuscript {mid} {row['file']}:{row['line']} {row['text']}")
    for mid, row in manuscript.items():
        if mid not in linked and row["high_impact"].strip() == "Y":
            print(f"manual {mid} {row['file']}:{row['line']} unlinked high-impact sentence")
    if not args.visual_links:
        print("manual review figures, tables and slides without a source map")
    for row in visual:
        ref = row["claim_ref"].strip()
        if ref and not CLAIM_ID.fullmatch(ref):
            raise DataError(f"invalid visual claim ID: {ref}")
        if ref == args.claim or not ref:
            kind = "visual" if ref else "manual"
            print(f"{kind} {row['artifact']} {row['location']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("claims")
    c.add_argument("contract")
    c.add_argument("-o", "--out")
    g = sub.add_parser("gate")
    g.add_argument("contract")
    g.add_argument("ledger")
    g.add_argument("--json", action="store_true")
    k = sub.add_parser("check-links")
    k.add_argument("ms_ledger")
    k.add_argument("links")
    k.add_argument("ledger")
    impact = sub.add_parser("impact", help="locate uses of a corrected research claim")
    impact.add_argument("claim")
    impact.add_argument("ms_ledger")
    impact.add_argument("links")
    impact.add_argument("--visual-links")
    args = ap.parse_args(argv)
    try:
        return {"claims": cmd_claims, "gate": cmd_gate, "check-links": cmd_check_links, "impact": cmd_impact}[args.cmd](args)
    except (DataError, OSError, UnicodeError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
