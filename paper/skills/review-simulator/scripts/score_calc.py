#!/usr/bin/env python3
"""Deterministic scorecard calculator for a simulated review.

Python 3.9+, standard library only. It validates, aggregates, applies gates, and maps
labels. It never invents a dimension score: the reviewer supplies those, with evidence.

Scale, weights, coverage thresholds, gate caps, and confidence arithmetic follow the
rubric of the AAAI review simulator in Great-AAAI-Writing-Skills (HansonLegacy, MIT
License), modules/review-simulator/scoring-rubric.md, rewritten as a compact
venue-agnostic script. The numbers are a versioned heuristic of this project, not an
official venue scale and not an acceptance model.

Input JSON:
{
  "paper_type": "theory|model_method|benchmark_resource|application_driven",
  "dimensions": {
    "significance": {"status": "assessed", "score": 4.0, "evidence": ["Sec 1"]},
    "evidence":     {"status": "unavailable_to_reviewer"},
    ...
  },
  "gates": [{"id": "UNSUPPORTED_CENTRAL_CLAIM", "evidence": "Table 2", "resolution": "..."}],
  "confidence": {"material": 2, "verification": 1, "domain_match": 0}
}
Statuses: assessed, missing_in_paper (both need a score), unavailable_to_reviewer
(counts in the coverage denominator only), not_applicable (excluded entirely).
Usage: python score_calc.py scorecard.json [--json]
Exit code 0 ok, 2 invalid input.
"""

from __future__ import annotations

import argparse
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

DIMS = ["significance", "novelty", "soundness", "evidence", "clarity", "related_work", "reproducibility"]
WEIGHTS = {
    "theory": [0.15, 0.20, 0.30, 0.10, 0.10, 0.08, 0.07],
    "model_method": [0.15, 0.20, 0.20, 0.25, 0.08, 0.07, 0.05],
    "benchmark_resource": [0.20, 0.12, 0.15, 0.25, 0.08, 0.08, 0.12],
    "application_driven": [0.20, 0.15, 0.20, 0.20, 0.10, 0.07, 0.08],
}
GATES = {
    "FATAL_VALIDITY": Decimal("1.0"),
    "UNSUPPORTED_CENTRAL_CLAIM": Decimal("2.0"),
    "CORE_NOVELTY_UNESTABLISHED": Decimal("2.5"),
    "DECISIVE_EVIDENCE_MISSING": Decimal("2.5"),
}
BINS = [(Decimal("5.5"), "Strong Accept"), (Decimal("4.5"), "Accept"), (Decimal("3.5"), "Weak Accept"),
        (Decimal("2.5"), "Borderline"), (Decimal("1.5"), "Weak Reject"), (Decimal("0.5"), "Reject"),
        (Decimal("0"), "Strong Reject")]
CONF_LABELS = ["No confidence", "Very Low", "Low", "Medium", "High", "Very High"]
REQUIRED = ["significance", "novelty", "soundness"]


class InputError(ValueError):
    pass


def dec(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{field} must be a JSON number")
    return Decimal(str(value))


def round1(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def label_for(score: Decimal) -> str:
    for lower, name in BINS:
        if score >= lower:
            return name
    return BINS[-1][1]


def compute(card: dict) -> dict:
    ptype = card.get("paper_type")
    if ptype not in WEIGHTS:
        raise InputError(f"paper_type must be one of {sorted(WEIGHTS)}")
    weights = dict(zip(DIMS, (Decimal(str(w)) for w in WEIGHTS[ptype])))
    dims = card.get("dimensions") or {}
    unknown = set(dims) - set(DIMS)
    if unknown:
        raise InputError(f"unknown dimension(s): {sorted(unknown)}")

    applicable = Decimal(0)
    assessed_w = Decimal(0)
    weighted = Decimal(0)
    unscored_required = []
    rows = []
    for d in DIMS:
        entry = dims.get(d)
        if entry is None:
            raise InputError(f"dimension {d} is missing; mark it not_applicable or unavailable_to_reviewer")
        status = entry.get("status")
        if status == "not_applicable":
            rows.append((d, status, None))
            continue
        applicable += weights[d]
        if status in ("assessed", "missing_in_paper"):
            score = dec(entry.get("score"), f"{d}.score")
            if score < 0 or score > 6 or (score * 2) % 1 != 0:
                raise InputError(f"{d}.score must be 0..6 in steps of 0.5")
            if not entry.get("evidence"):
                raise InputError(f"{d} needs at least one evidence location")
            assessed_w += weights[d]
            weighted += weights[d] * score
            rows.append((d, status, score))
        elif status == "unavailable_to_reviewer":
            if d in REQUIRED:
                unscored_required.append(d)
            rows.append((d, status, None))
        else:
            raise InputError(f"{d}.status invalid: {status!r}")

    coverage = (assessed_w / applicable) if applicable else Decimal(0)
    out = {"paper_type": ptype, "coverage": float(round(coverage, 3)), "dimensions": [
        {"id": d, "status": s, "score": (float(v) if v is not None else None)} for d, s, v in rows]}

    caps = []
    for g in card.get("gates") or []:
        gid = g.get("id")
        if gid not in GATES:
            raise InputError(f"unknown gate {gid!r}; allowed {sorted(GATES)}")
        if not g.get("evidence"):
            raise InputError(f"gate {gid} needs an evidence location; no location means no gate")
        caps.append((gid, GATES[gid]))
    out["gates"] = [{"id": g, "cap": float(c)} for g, c in caps]

    # Confidence
    conf = card.get("confidence") or {}
    material = int(dec(conf.get("material", 0), "confidence.material"))
    verification = int(dec(conf.get("verification", 0), "confidence.verification"))
    domain = int(dec(conf.get("domain_match", 0), "confidence.domain_match"))
    if not (0 <= material <= 2 and 0 <= verification <= 2 and 0 <= domain <= 1):
        raise InputError("confidence components: material 0-2, verification 0-2, domain_match 0-1")
    confidence = material + verification + domain
    if material == 0:
        confidence = min(confidence, 1)
    elif material == 1:
        confidence = min(confidence, 3)
    out["confidence"] = {"value": confidence, "label": CONF_LABELS[confidence]}

    if confidence == 0 or unscored_required or coverage < Decimal("0.60") or applicable == 0:
        reason = ("confidence 0" if confidence == 0 else
                  f"required dimension(s) unscored: {unscored_required}" if unscored_required else
                  "coverage below 0.60")
        out.update(overall=None, recommendation="Insufficient information", note=reason)
    else:
        raw = weighted / assessed_w
        capped = min([raw] + [c for _, c in caps])
        final = round1(capped)
        out.update(raw=float(round(raw, 3)), overall=float(final), recommendation=label_for(final),
                   provisional=bool(coverage < Decimal("0.80")))
    out["disclaimer"] = ("Diagnostic simulation. Not an official venue score, not an acceptance "
                         "probability, not a consensus of real reviewers.")
    return out


def render(res: dict) -> str:
    lines = ["Scorecard", f"Paper type: {res['paper_type']}  Coverage: {res['coverage']:.0%}"]
    for r in res["dimensions"]:
        lines.append(f"  {r['id']:<16} {r['status']:<24} {'' if r['score'] is None else r['score']}")
    for g in res["gates"]:
        lines.append(f"Gate {g['id']} caps Overall at {g['cap']}")
    if res["overall"] is None:
        lines.append(f"Final Overall Score: N/A ({res['note']})")
    else:
        tag = " PROVISIONAL" if res.get("provisional") else ""
        lines.append(f"Raw: {res['raw']}  Final Overall Score: {res['overall']} / 6.0 - {res['recommendation']}{tag}")
    lines.append(f"Assessment Confidence: {res['confidence']['value']} / 5 - {res['confidence']['label']}")
    lines.append(res["disclaimer"])
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Simulated-review scorecard calculator")
    ap.add_argument("scorecard", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        card = json.loads(args.scorecard.read_text(encoding="utf-8"))
        res = compute(card)
    except (OSError, json.JSONDecodeError, InputError) as e:
        print(f"score_calc: {e}", file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2) if args.json else render(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
