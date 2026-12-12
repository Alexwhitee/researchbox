#!/usr/bin/env python3
"""Validate an experiment-cards file produced by the experiment-plan skill.

  python validate_cards.py cards.json            human-readable report
  python validate_cards.py cards.json --json     machine-readable report
  python validate_cards.py cards.json --strict   warnings also fail

The file is JSON (stdlib only). `.yaml`/`.yml` files are read when PyYAML is installed;
otherwise the script prints an install hint and exits 3.

Exit codes: 0 clean (warnings allowed unless --strict), 1 validation errors,
2 file or usage problem, 3 missing optional dependency.

Hard rules checked (errors):
  - every card has all required fields, non-empty, and a unique id E####
  - claim_id refers to a declared claim
  - a card that is approved/running/completed/failed/audited carries a named approver, a date,
    a stop condition, an acceptance condition, a rejection condition, and no placeholder text
  - cheap_evaluation and debug cards are labelled PRELIMINARY_NON_PAPER, never formal evidence
  - dependencies exist and are acyclic
  - ablation cards declare an unlock_condition, depend on a P0 card, and, once approved, only
    after every dependency is completed or audited
  - the summed GPU-hours of non-cut cards stay within the declared total budget
Soft rules (warnings): missing seed protocol on a formal card, unnumbered budget, more than
two primary claims, a claim with no card, P0 cards that are not formal evidence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

STATUSES = ["draft", "approved", "running", "completed", "failed", "audited"]
LIVE = {"approved", "running", "completed", "failed", "audited"}
DONE = {"completed", "audited"}
PRIORITIES = ["P0", "P1", "P2", "P3"]
MODES = ["full_evaluation", "ablation", "diagnostic", "cheap_evaluation", "debug"]
LABELS = ["FORMAL_CLAIM_EVIDENCE", "PRELIMINARY_NON_PAPER"]
PRELIMINARY_MODES = {"cheap_evaluation", "debug", "diagnostic"}

REQUIRED_TEXT = [
    "purpose", "hypothesis", "expected_supporting_result", "falsifying_result",
    "expected_information_gain", "stop_condition",
]
REQUIRED_LISTS = ["changed_variables", "controlled_variables", "datasets", "metrics"]
REQUIRED_KEYS = (
    ["id", "status", "claim_id", "priority", "mode", "evidence_label"] + REQUIRED_TEXT
    + REQUIRED_LISTS + ["baselines", "seed_protocol", "possible_confounders", "dependencies",
                        "budget", "completion_contract", "approval"]
)
PLACEHOLDER = re.compile(r"^\s*(todo|tbd|tba|n/?a|none|\.\.\.|…|\?+|fill (me )?in|待定|待补)\s*$", re.I)
ID_RE = re.compile(r"^E[0-9]{4}$")


def load(path: Path):
    suffix = path.suffix.lower()
    text = path.read_text(encoding="utf-8")
    if suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ModuleNotFoundError:
            print("PyYAML is needed to read YAML cards: python -m pip install pyyaml "
                  "(or store the cards as .json).", file=sys.stderr)
            raise SystemExit(3)
        return yaml.safe_load(text)
    return json.loads(text)


def blank(value) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, dict)):
        return len(value) == 0
    return False


def placeholder(value) -> bool:
    return isinstance(value, str) and bool(PLACEHOLDER.match(value))


def check_budget(budget, tag, errors):
    if not isinstance(budget, dict):
        errors.append(f"{tag}: budget must be an object")
        return
    for name in ("gpu_hours", "wall_hours", "api_cost"):
        if name in budget:
            value = budget[name]
            if type(value) not in (int, float) or not 0 <= value < math.inf:
                errors.append(f"{tag}: {name} must be a finite non-negative number")


def gpu_hours(card) -> float | None:
    b = card.get("budget")
    if isinstance(b, dict):
        v = b.get("gpu_hours")
        if type(v) in (int, float) and 0 <= v < math.inf:
            return float(v)
    return None


def find_cycle(graph: dict[str, list[str]]):
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(node):
        state[node] = 1
        stack.append(node)
        for nxt in graph.get(node, []):
            if nxt not in graph:
                continue
            if state.get(nxt) == 1:
                return stack[stack.index(nxt):] + [nxt]
            if state.get(nxt) is None:
                found = visit(nxt)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None

    for n in graph:
        if state.get(n) is None:
            found = visit(n)
            if found:
                return found
    return None


def validate(data) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warns: list[str] = []
    if not isinstance(data, dict):
        return ["top level must be an object with 'claims' and 'cards'"], [], {}
    claims = data.get("claims")
    cards = data.get("cards")
    if not isinstance(claims, list) or not claims:
        errors.append("'claims' must be a non-empty list")
        claims = []
    if not isinstance(cards, list) or not cards:
        errors.append("'cards' must be a non-empty list")
        cards = []

    claim_ids = set()
    for i, c in enumerate(claims):
        if not isinstance(c, dict) or blank(c.get("id")) or blank(c.get("statement")):
            errors.append(f"claims[{i}]: needs 'id' and 'statement'")
            continue
        if blank(c.get("minimum_convincing_evidence")):
            errors.append(f"claim {c['id']}: needs 'minimum_convincing_evidence'")
        alternative = c.get("anti_claim")
        if (not isinstance(alternative, str) or blank(alternative) or placeholder(alternative)
                or re.fullmatch(r"\s*<[^>]*>\s*", alternative)
                or alternative.strip() == str(c["statement"]).strip()):
            warns.append(f"claim {c['id']}: anti_claim must name a distinct alternative explanation")
        if c["id"] in claim_ids:
            errors.append(f"claim {c['id']}: duplicate claim id")
        claim_ids.add(c["id"])
    primary = [c for c in claims if isinstance(c, dict) and c.get("primary") is True]
    if len(primary) > 2:
        warns.append(f"{len(primary)} primary claims; prefer at most two")

    by_id: dict[str, dict] = {}
    for idx, card in enumerate(cards):
        if not isinstance(card, dict):
            errors.append(f"cards[{idx}]: must be an object")
            continue
        cid = card.get("id")
        tag = cid if isinstance(cid, str) else f"cards[{idx}]"
        if not isinstance(cid, str) or not ID_RE.match(cid):
            errors.append(f"{tag}: id must look like E0001")
        elif cid in by_id:
            errors.append(f"{tag}: duplicate card id")
        else:
            by_id[cid] = card
        for k in REQUIRED_KEYS:
            if k not in card:
                errors.append(f"{tag}: missing field '{k}'")
        for k in REQUIRED_TEXT:
            if k in card and blank(card[k]):
                errors.append(f"{tag}: '{k}' is empty")
        for k in REQUIRED_LISTS:
            if k in card and (not isinstance(card[k], list) or not card[k]):
                errors.append(f"{tag}: '{k}' must be a non-empty list")
        if card.get("status") not in STATUSES:
            errors.append(f"{tag}: status must be one of {STATUSES}")
        if (card.get("card_status", card.get("status")) != card.get("status")
                or ("approved" in card and card["approved"] is not (card.get("status") == "approved"))):
            errors.append(f"{tag}: conflicting approval fields")
        check_budget(card.get("budget"), tag, errors)
        if card.get("priority") not in PRIORITIES:
            errors.append(f"{tag}: priority must be one of {PRIORITIES}")
        if card.get("mode") not in MODES:
            errors.append(f"{tag}: mode must be one of {MODES}")
        if card.get("evidence_label") not in LABELS:
            errors.append(f"{tag}: evidence_label must be one of {LABELS}")
        if claim_ids and card.get("claim_id") not in claim_ids:
            errors.append(f"{tag}: claim_id {card.get('claim_id')!r} is not a declared claim")
        cc = card.get("completion_contract")
        if not isinstance(cc, dict):
            errors.append(f"{tag}: completion_contract must be an object")
            cc = {}
        else:
            for k in ("acceptance_condition", "rejection_condition"):
                if blank(cc.get(k)):
                    errors.append(f"{tag}: completion_contract.{k} is empty")
            checks = cc.get("minimum_required_checks")
            if not isinstance(checks, list) or not checks:
                errors.append(f"{tag}: completion_contract.minimum_required_checks must be a non-empty list")
        if card.get("mode") in PRELIMINARY_MODES and card.get("evidence_label") == "FORMAL_CLAIM_EVIDENCE":
            errors.append(f"{tag}: {card.get('mode')} results can never be formal claim evidence; "
                          "label PRELIMINARY_NON_PAPER")
        if card.get("status") in LIVE:
            ap = card.get("approval") if isinstance(card.get("approval"), dict) else {}
            if blank(ap.get("approved_by")) or blank(ap.get("approved_at")):
                errors.append(f"{tag}: status {card.get('status')} needs approval.approved_by and approved_at")
            for k in ("stop_condition", "expected_supporting_result", "falsifying_result"):
                if blank(card.get(k)) or placeholder(card.get(k)):
                    errors.append(f"{tag}: status {card.get('status')} requires a real {k}")
            for k in ("acceptance_condition", "rejection_condition"):
                if blank(cc.get(k)) or placeholder(cc.get(k)):
                    errors.append(f"{tag}: status {card.get('status')} requires a real completion_contract.{k}")
        sp = card.get("seed_protocol")
        if card.get("evidence_label") == "FORMAL_CLAIM_EVIDENCE" and isinstance(sp, dict):
            seeds = sp.get("seeds", [])
            has_seeds = (isinstance(seeds, list) and bool(seeds) and all(type(x) is int for x in seeds)
                         and len(set(seeds)) == len(seeds))
            if "seeds" in sp and not has_seeds:
                errors.append(f"{tag}: seeds must be distinct integers")
            has_seeds = has_seeds or (type(sp.get("n_seeds")) is int and sp["n_seeds"] >= 1)
            if not has_seeds and blank(sp.get("na_reason")):
                warns.append(f"{tag}: formal card without seeds, n_seeds or na_reason")
        elif card.get("evidence_label") == "FORMAL_CLAIM_EVIDENCE":
            warns.append(f"{tag}: formal card has no seed_protocol")
        if card.get("priority") == "P0" and card.get("evidence_label") == "PRELIMINARY_NON_PAPER" \
                and card.get("mode") not in {"debug", "cheap_evaluation"}:
            warns.append(f"{tag}: P0 card labelled preliminary; is this intended?")
        if gpu_hours(card) is None and card.get("mode") != "debug":
            warns.append(f"{tag}: budget has no numeric gpu_hours (use 0 for CPU-only)")

    # dependencies
    graph: dict[str, list[str]] = {}
    for cid, card in by_id.items():
        deps = card.get("dependencies")
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            errors.append(f"{cid}: dependencies must be a list")
            deps = []
        graph[cid] = [d for d in deps if isinstance(d, str)]
        for d in graph[cid]:
            if d not in by_id:
                errors.append(f"{cid}: dependency {d} does not exist")
            elif d == cid:
                errors.append(f"{cid}: depends on itself")
    cyc = find_cycle(graph)
    if cyc:
        errors.append("dependency cycle: " + " -> ".join(cyc))

    # ablation unlock
    for cid, card in by_id.items():
        if card.get("mode") != "ablation":
            continue
        if blank(card.get("unlock_condition")) or placeholder(card.get("unlock_condition")):
            errors.append(f"{cid}: ablation cards need an unlock_condition "
                          "(e.g. 'result-to-claim verdict for C1 is supported or partial')")
        deps = [by_id[d] for d in graph.get(cid, []) if d in by_id]
        if not any(d.get("priority") == "P0" for d in deps):
            errors.append(f"{cid}: ablation cards must depend on a P0 card (the main result they unlock from)")
        if card.get("status") in LIVE:
            bad = [d["id"] for d in deps if d.get("status") not in DONE]
            if bad:
                errors.append(f"{cid}: ablation is {card.get('status')} but dependencies {bad} are not completed/audited")

    # budget
    total_decl = None
    b = data.get("budget")
    if "budget" in data:
        check_budget(b, "plan", errors)
    if gpu_hours(data) is not None:
        total_decl = float(b["gpu_hours"])
    spent = sum(h for c in by_id.values() if (h := gpu_hours(c)) is not None)
    p0 = sum(h for c in by_id.values() if c.get("priority") == "P0" and (h := gpu_hours(c)) is not None)
    if total_decl is not None and spent > total_decl:
        errors.append(f"summed card budget {spent:g} GPU-hours exceeds declared total {total_decl:g}; "
                      "cut or re-prioritize cards")

    used = {c.get("claim_id") for c in by_id.values()}
    for cl in claims:
        if isinstance(cl, dict) and cl.get("id") and cl["id"] not in used:
            warns.append(f"claim {cl['id']} has no experiment card")

    runnable = [cid for cid, c in by_id.items()
                if c.get("status") == "approved" and all(by_id[d].get("status") in DONE for d in graph.get(cid, []) if d in by_id)]
    summary = {
        "cards": len(by_id),
        "by_priority": {p: sum(1 for c in by_id.values() if c.get("priority") == p) for p in PRIORITIES},
        "by_status": {s: sum(1 for c in by_id.values() if c.get("status") == s) for s in STATUSES},
        "gpu_hours_total": spent,
        "gpu_hours_p0": p0,
        "gpu_hours_declared": total_decl,
        "runnable_now": [] if errors else runnable,
    }
    return errors, warns, summary


def card_revision(card):
    protocol = {k: v for k, v in card.items() if k not in {
        "approval", "approved", "status", "card_status", "updated_at", "display_name", "status_note"}}
    raw = json.dumps(protocol, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def execution_card(plan, card_id):
    """Translate a strictly validated plan, preserving its scientific and approval fields."""
    errors, warnings, summary = validate(plan)
    if errors or warnings or card_id not in summary.get("runnable_now", []):
        raise ValueError(f"{card_id} not runnable: " + ", ".join(errors + warnings))
    card = next(c for c in plan["cards"] if c["id"] == card_id)
    return dict(card, experiment_id=card_id, card_revision=card_revision(card),
                estimated_budget=card["budget"], approved=True,
                paper_evidence_eligible=card["evidence_label"] == "FORMAL_CLAIM_EVIDENCE")


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate an experiment-cards file.")
    ap.add_argument("cards", help="path to cards .json (or .yaml with PyYAML)")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    ap.add_argument("--strict", action="store_true", help="warnings also fail")
    ap.add_argument("--execution-card", metavar="E0001", help="emit a single approved JSON card (strict)")
    args = ap.parse_args()
    path = Path(args.cards)
    if not path.is_file():
        print(f"error: no such file: {path}", file=sys.stderr)
        return 2
    try:
        data = load(path)
    except json.JSONDecodeError as exc:
        print(f"error: {path} is not valid JSON: {exc}", file=sys.stderr)
        return 2
    errors, warns, summary = validate(data)
    failed = bool(errors) or ((args.strict or args.execution_card) and bool(warns))
    if failed and summary:
        summary["runnable_now"] = []
    if args.execution_card:
        try:
            print(json.dumps(execution_card(data, args.execution_card), ensure_ascii=False, allow_nan=False))
            return 0
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 1
    if args.json:
        print(json.dumps({"ok": not failed, "errors": errors, "warnings": warns, "summary": summary},
                         ensure_ascii=False, indent=2))
    else:
        for e in errors:
            print(f"ERROR: {e}")
        for w in warns:
            print(f"WARN: {w}")
        if summary:
            print(f"cards={summary['cards']} priority={summary['by_priority']} status={summary['by_status']}")
            print(f"gpu_hours: total={summary['gpu_hours_total']:g} p0={summary['gpu_hours_p0']:g} "
                  f"declared={summary['gpu_hours_declared']}")
            print(f"runnable now (approved, dependencies done): {summary['runnable_now'] or 'none'}")
        print("validate: " + ("FAILED" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
