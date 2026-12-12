#!/usr/bin/env python3
"""Claim ledger tools for result-to-claim (standard library only).

  python claim_ledger.py init OUT.csv
      write an empty ledger with the standard columns and one example row
  python claim_ledger.py validate LEDGER.csv --root RESULTS_DIR [--strict]
      reject verdicts that are not backed by evidence that exists

This checks bookkeeping, not science. It cannot tell whether evidence supports a claim; it only refuses
verdicts of yes or partial that point at nothing, at a missing file, or at a file that does not contain the
cited number, and flags wording that outruns the stated scope.

Exit codes: 0 clean, 1 errors (or warnings with --strict), 2 usage or file error.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path

MANAGED_LEDGER_VERSION = 1
FIELDS = [
    "claim_id", "claim", "n_datasets", "n_seeds", "value", "evidence_pointer", "raw_output_read",
    "eval_type", "integrity_status", "verdict", "confidence", "supports", "does_not_support",
    "missing_evidence", "revision", "next_step", "reason",
]
VERDICTS = {"yes", "partial", "no", "REVIEW_UNAVAILABLE"}
CONFIDENCE = {"high", "medium", "low"}
EVAL_TYPES = {"real_gt", "synthetic_proxy", "self_supervised_proxy", "simulation_only", "human_eval", ""}
INTEGRITY = {"pass", "warn", "fail", "unavailable", ""}
SCOPE_WORDS = re.compile(r"\b(comprehensive|extensive|robust\w*|general\w*|across|always|all|consistent\w*)\b", re.I)
NUM = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")

EXAMPLE = {
    "claim_id": "C1", "claim": "Method X improves accuracy over baseline Y on benchmark Z",
    "n_datasets": "1", "n_seeds": "5", "value": "85.3", "evidence_pointer": "results/main.json#acc",
    "raw_output_read": "Y", "eval_type": "real_gt", "integrity_status": "pass", "verdict": "partial",
    "confidence": "medium", "supports": "+2.1 points over Y on Z, mean of 5 seeds",
    "does_not_support": "no evidence on other datasets", "missing_evidence": "second dataset",
    "revision": "weaken to 'on Z'", "next_step": "experiment-plan: add dataset B", "reason": "",
}


def to_int(s: str):
    try:
        return int(str(s).strip())
    except ValueError:
        return None


def split_pointer(ptr: str):
    """Return (path, key, line) from 'path', 'path#key' or 'path:line'."""
    key = line = None
    if "#" in ptr:
        ptr, key = ptr.split("#", 1)
    m = re.match(r"^(.*):(\d+)$", ptr)
    if m and not re.match(r"^[A-Za-z]$", m.group(1)):
        ptr, line = m.group(1), int(m.group(2))
    return ptr.strip(), (key or None), line


def file_numbers(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    nums = []
    if path.suffix.lower() == ".json":
        try:
            nums = _json_numbers(json.loads(text))
        except json.JSONDecodeError:
            nums = []
    if not nums:
        nums = [float(t) for t in NUM.findall(text)]
    return nums, text


def _json_numbers(obj):
    out = []
    if isinstance(obj, bool):
        return out
    if isinstance(obj, (int, float)):
        out.append(float(obj))
    elif isinstance(obj, str):
        out.extend(float(t) for t in NUM.findall(obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            out.extend(_json_numbers(v))
    elif isinstance(obj, list):
        for v in obj:
            out.extend(_json_numbers(v))
    return out


def value_present(value: str, found: list[float], text: str) -> bool:
    v = value.strip().strip('"').strip("'")
    pct = v.endswith("%")
    core = v[:-1] if pct else v
    try:
        claim = float(core)
    except ValueError:
        return v in text
    m = re.search(r"\.(\d+)", core)
    dec = len(m.group(1)) if m else 0
    options = [(claim, dec), (claim / 100.0, dec + 2)]
    if not pct:
        options.append((claim * 100.0, max(dec - 2, 0)))
    for cand, d in options:
        tol = 0.5 * 10 ** (-d) + 1e-12
        if any(abs(f - cand) <= tol for f in found):
            return True
    return False


def comparison_errors(report, cid, key, value, root):
    if report.get("claim_id") != cid:
        return ["comparison report is for a different claim"]
    if report.get("status") != "PASS" or report.get("eligible_for_formal") is not True:
        return ["comparison report is ineligible for formal evidence"]
    try:
        metric = report["metrics"][key]
        numeric = float(value.rstrip("%"))
        if value.endswith("%") and key.endswith("_accuracy"):
            numeric /= 100
        elif value.endswith("%"):
            return ["comparison percentages apply only to accuracy; use the reported delta in points or the raw ratio"]
        if type(metric) not in (int, float) or not math.isclose(metric, numeric, rel_tol=1e-9, abs_tol=1e-12):
            return ["cited value differs from the selected comparison metric"]
        sources = report["sources"]
        if not isinstance(sources, dict) or not sources:
            return ["comparison report lacks source hashes"]
        for name, expected in sources.items():
            path = (root / name).resolve()
            if not path.is_relative_to(root):
                return ["comparison source is outside the evidence root"]
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            if digest.hexdigest() != expected:
                return [f"comparison source changed: {name}"]
    except (KeyError, TypeError, ValueError, OSError) as exc:
        return [f"comparison metric or source could not be verified: {exc}"]
    return []


def json_metric(report, key, value, precise):
    node = report
    for part in key.split(".") if key else ():
        if not isinstance(node, dict) or part not in node:
            raise ValueError(f"key {key!r} not found")
        node = node[part]
    if precise and (not key or type(node) not in (int, float) or not value):
        raise ValueError("formal evidence needs a scalar metric path and value")
    if not value:
        return
    nums = _json_numbers(node) if isinstance(node, (list, dict)) else [node]
    pct = value.endswith("%")
    ratio = bool(re.search(r"(^|[._])(acc(uracy)?|recall|precision|f1|em|auc)([._]|$)", key or "", re.I))
    if pct and not ratio:
        raise ValueError("percentage on a non-ratio metric")
    number = float(value[:-1] if pct else value)
    candidates = [number / 100] if pct else [number]
    if not precise and ratio and not pct and 1 < number <= 100:
        candidates.append(number / 100)  # legacy percentage without a % suffix
    if not any(type(n) in (float, int) and math.isfinite(n) and math.isclose(n, c, rel_tol=1e-9, abs_tol=1e-12)
               for n in nums for c in candidates):
        raise ValueError(f"cited value {value!r} differs from {key!r} (evidence_not_found)")


def validate(rows, root: Path, *, precise=False, managed=False):
    errors: list[str] = []
    warns: list[str] = []
    seen = set()
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        cid = (r.get("claim_id") or "").strip() or f"line{i}"
        tag = f"{cid}"
        if cid in seen:
            errors.append(f"{tag}: duplicate claim_id")
        seen.add(cid)
        verdict = (r.get("verdict") or "").strip()
        conf = (r.get("confidence") or "").strip()
        integ = (r.get("integrity_status") or "").strip()
        etype = (r.get("eval_type") or "").strip()
        if verdict not in VERDICTS:
            errors.append(f"{tag}: verdict {verdict!r} must be one of yes, partial, no, REVIEW_UNAVAILABLE")
            continue
        if verdict == "REVIEW_UNAVAILABLE":
            continue
        if conf not in CONFIDENCE:
            errors.append(f"{tag}: confidence {conf!r} must be high, medium or low")
        if etype not in EVAL_TYPES:
            errors.append(f"{tag}: eval_type {etype!r} not recognised")
        if integ not in INTEGRITY:
            errors.append(f"{tag}: integrity_status {integ!r} not recognised")
        ptr = (r.get("evidence_pointer") or "").strip()
        read = (r.get("raw_output_read") or "").strip().upper()
        value = (r.get("value") or "").strip()
        if verdict in ("yes", "partial"):
            if not ptr:
                errors.append(f"{tag}: {verdict} without evidence_pointer")
            if read != "Y":
                errors.append(f"{tag}: {verdict} requires raw_output_read=Y (the raw output must have been opened)")
        if verdict == "no" and not (r.get("reason") or "").strip():
            errors.append(f"{tag}: no without a reason")
        # In managed analysis ledger_map already sets the ceiling, including blocked rows.
        if not managed:
            if verdict == "yes" and conf == "low":
                errors.append(f"{tag}: yes with low confidence; treat as inconclusive or add evidence")
            if integ == "fail":
                if verdict == "yes":
                    errors.append(f"{tag}: yes while integrity_status is fail")
                if conf != "low":
                    errors.append(f"{tag}: integrity_status fail requires low confidence")
            if verdict == "yes" and etype in ("synthetic_proxy", "self_supervised_proxy") and not (r.get("revision") or "").strip():
                errors.append(f"{tag}: {etype} evaluation caps the claim; a yes needs a revision that states the proxy scope")
        if ptr:
            path_s, key, _line = split_pointer(ptr)
            p = (root / path_s).resolve()
            if not p.is_relative_to(root.resolve()):
                errors.append(f"{tag}: evidence outside the evidence root")
            elif not p.is_file():
                errors.append(f"{tag}: evidence_pointer file not found under root: {path_s}")
            else:
                nums, text = file_numbers(p)
                report = None
                if verdict in ("yes", "partial") and p.suffix.lower() == ".json":
                    try:
                        report = json.loads(text)
                    except json.JSONDecodeError:
                        pass
                if isinstance(report, dict) and report.get("format") == "researchbox-comparison-v1":
                    evidence_root = root.resolve()
                    if not p.resolve().is_relative_to(evidence_root):
                        errors.append(f"{tag}: comparison report is outside the evidence root")
                    else:
                        errors.extend(f"{tag}: {error}" for error in comparison_errors(report, cid, key, value, evidence_root))
                elif p.suffix.lower() == ".json" and verdict in ("yes", "partial"):
                    try:
                        if report is None:
                            raise ValueError("invalid JSON evidence")
                        json_metric(report, key, value, precise)
                    except (ValueError, TypeError, OverflowError) as exc:
                        errors.append(f"{tag}: {exc}")
                elif precise and verdict in ("yes", "partial"):
                    errors.append(f"{tag}: formal evidence needs a JSON metric or a comparison report")
                else:
                    if key and key not in text:
                        errors.append(f"{tag}: key {key!r} not found in {path_s}")
                    if value and not value_present(value, nums, text):
                        errors.append(f"{tag}: cited value {value!r} does not occur in {path_s} (evidence_not_found)")
        # warnings
        claim = r.get("claim") or ""
        nd, ns = to_int(r.get("n_datasets", "")), to_int(r.get("n_seeds", ""))
        if SCOPE_WORDS.search(claim) and ((nd is not None and nd < 2) or (ns is not None and ns < 3)):
            warns.append(f"{tag}: wording suggests breadth ({SCOPE_WORDS.search(claim).group(0)!r}) but n_datasets={nd}, n_seeds={ns}")
        if verdict == "partial":
            if not (r.get("does_not_support") or "").strip():
                warns.append(f"{tag}: partial with empty does_not_support")
            if not (r.get("revision") or "").strip():
                warns.append(f"{tag}: partial with empty revision (what is the narrower claim?)")
        if verdict in ("partial", "no") and not (r.get("next_step") or "").strip():
            warns.append(f"{tag}: {verdict} with empty next_step")
        if verdict == "yes" and integ == "unavailable":
            warns.append(f"{tag}: yes without an integrity audit; label it provisional")
    return errors, warns


def cmd_init(args) -> int:
    out = Path(args.out)
    if out.exists() and not args.force:
        print(f"error: {out} exists (use --force)", file=sys.stderr)
        return 2
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerow(EXAMPLE)
    print(f"wrote {out}")
    return 0


def cmd_validate(args) -> int:
    ledger = Path(args.ledger)
    root = Path(args.root)
    if not ledger.is_file():
        print(f"error: no such file: {ledger}", file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f"error: --root is not a directory: {root}", file=sys.stderr)
        return 2
    with ledger.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    missing = {"claim_id", "claim", "verdict", "confidence", "evidence_pointer"} - set(rows[0].keys() if rows else [])
    if not rows or missing:
        print(f"error: ledger is empty or lacks columns {sorted(missing)}", file=sys.stderr)
        return 2
    errors, warns = validate(rows, root, precise=args.precise)
    counts: dict[str, int] = {}
    for r in rows:
        counts[(r.get("verdict") or "").strip()] = counts.get((r.get("verdict") or "").strip(), 0) + 1
    print("ledger: " + str(len(rows)) + " rows | " + ", ".join(f"{k or '?'}={v}" for k, v in sorted(counts.items())))
    for e in errors:
        print(f"  ERROR: {e}")
    for w in warns:
        print(f"  WARN: {w}")
    if errors:
        print(f"validate: {len(errors)} error(s)")
        return 1
    if warns and args.strict:
        print(f"validate: {len(warns)} warning(s) under --strict")
        return 1
    print("validate: ok (evidence exists; whether it supports the claim is still a judgment)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Claim ledger tools for result-to-claim.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init", help="write an empty ledger")
    i.add_argument("out")
    i.add_argument("--force", action="store_true")
    i.set_defaults(fn=cmd_init)
    v = sub.add_parser("validate", help="check the ledger against the result files")
    v.add_argument("ledger")
    v.add_argument("--root", required=True, help="directory the evidence pointers are relative to")
    v.add_argument("--strict", action="store_true")
    v.add_argument("--precise", action="store_true", help="require exact scalar JSON or comparison metrics")
    v.set_defaults(fn=cmd_validate)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
