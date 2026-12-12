#!/usr/bin/env python3
"""Mechanical pre-checks for result-audit (standard library only).

Subcommands
  evidence CLAIMS.csv --root DIR   does each claimed number occur in its cited result file
  deadcode DIR                     metric-like functions that are defined but never referenced
  normalize DIR                    lines that divide by statistics of what looks like model output
  compare SPEC.json --root DIR     recompute a declared paired comparison

These are lexical leads for a human or a reviewing model. They never decide that an evaluation is honest
or dishonest.

CLAIMS.csv columns: id, value, source, and optionally key.
  value   the number or string as claimed (for example 85.3 or 0.853 or "85.3%")
  source  result file path relative to --root (a glob is allowed)
  key     optional metric name that must also occur in the file

evidence statuses: verified | value_not_found | path_missing | unparseable
  verified only means the value is present in the file; whether it supports the claim is a judgment.

Exit codes: 0 no findings, 1 findings, 2 usage or file error.
"""

from __future__ import annotations

import argparse
import ast
import csv
import glob
import json
import re
import sys
from pathlib import Path

MANAGED_PAIR_VERSION = 1
NUM = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
METRIC_NAME = re.compile(
    r"(metric|score|accuracy|acc|f1|auc|bleu|rouge|loss|error|mae|mse|rmse|precision|recall|iou|map|eval|"
    r"perplexity|ppl|cider|psnr|ssim|wer|cer)",
    re.IGNORECASE,
)
DIV_STAT = re.compile(
    r"/\s*\(?\s*(?:np\.|numpy\.|torch\.|jnp\.|tf\.)?(?:max|min|amax|amin|mean|median)\s*\(\s*"
    r"(?:\w*(?:pred|out|score|logit|estimate|hat)\w*)",
    re.IGNORECASE,
)
DIV_METHOD = re.compile(
    r"/\s*\(?\s*\w*(?:pred|out|score|logit|estimate|hat)\w*\s*\.\s*(?:max|min|mean|median|amax|amin)\s*\(",
    re.IGNORECASE,
)
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", ".mypy_cache", ".pytest_cache"}


def decimals(text: str) -> int:
    m = re.search(r"\.(\d+)", text)
    return len(m.group(1)) if m else 0


def parse_claim(value: str):
    v = value.strip().strip('"').strip("'")
    pct = v.endswith("%")
    core = v[:-1] if pct else v
    try:
        return float(core), decimals(core), pct
    except ValueError:
        return None


def numbers_in(text: str) -> list[float]:
    out = []
    for tok in NUM.findall(text):
        try:
            out.append(float(tok))
        except ValueError:
            pass
    return out


def json_numbers(obj) -> list[float]:
    out: list[float] = []
    if isinstance(obj, bool):
        return out
    if isinstance(obj, (int, float)):
        out.append(float(obj))
    elif isinstance(obj, str):
        out.extend(numbers_in(obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            out.extend(json_numbers(v))
    elif isinstance(obj, list):
        for v in obj:
            out.extend(json_numbers(v))
    return out


def file_numbers(path: Path) -> tuple[list[float], str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() == ".json":
        try:
            return json_numbers(json.loads(text)), text
        except json.JSONDecodeError:
            pass
    return numbers_in(text), text


def matches(claim: float, dec: int, pct: bool, found: list[float]) -> bool:
    # (candidate stored value, rounding precision of the claim expressed in stored units)
    options = [(claim, dec)]
    options.append((claim / 100.0, dec + 2))  # claimed 85.3 (%), stored as 0.853
    if not pct:
        options.append((claim * 100.0, max(dec - 2, 0)))  # claimed 0.853, stored as 85.3
    for cand, d in options:
        tol = 0.5 * 10 ** (-d)
        for f in found:
            if abs(f - cand) <= tol + 1e-12:
                return True
    return False


def cmd_evidence(args) -> int:
    root = Path(args.root)
    if not root.is_dir():
        print(f"error: --root {root} is not a directory", file=sys.stderr)
        return 2
    claims_path = Path(args.claims)
    if not claims_path.is_file():
        print(f"error: no such file: {claims_path}", file=sys.stderr)
        return 2
    with claims_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    need = {"id", "value", "source"}
    if not rows or not need <= set(rows[0].keys()):
        print(f"error: CSV needs columns {sorted(need)}", file=sys.stderr)
        return 2
    results = []
    for r in rows:
        status, detail = "unparseable", ""
        value = (r.get("value") or "").strip()
        source = (r.get("source") or "").strip()
        if not value or not source:
            results.append((r["id"], value, source, status, "empty value or source"))
            continue
        files = [Path(p) for p in glob.glob(str(root / source))]
        files = [p for p in files if p.is_file()]
        if not files:
            results.append((r["id"], value, source, "path_missing", "no file matches under --root"))
            continue
        parsed = parse_claim(value)
        hit = False
        for p in files:
            nums, text = file_numbers(p)
            if parsed is not None:
                ok = matches(parsed[0], parsed[1], parsed[2], nums)
            else:
                ok = value in text
            key = (r.get("key") or "").strip()
            if ok and key and key not in text:
                ok = False
                detail = f"value present but key {key!r} not in file"
            if ok:
                hit = True
                detail = str(p.relative_to(root)) if root in p.parents else str(p)
                break
        results.append((r["id"], value, source, "verified" if hit else "value_not_found", detail))
    summary: dict[str, int] = {}
    for _, _, _, st, _ in results:
        summary[st] = summary.get(st, 0) + 1
    if args.json:
        print(json.dumps({
            "results": [dict(id=a, value=b, source=c, status=d, detail=e) for a, b, c, d, e in results],
            "summary": summary,
        }, ensure_ascii=False, indent=2))
    else:
        for a, b, c, d, e in results:
            print(f"{a}\t{b}\t{d}\t{c}\t{e}")
        print("summary: " + ", ".join(f"{k}={v}" for k, v in sorted(summary.items())))
        print("note: verified only means the number is present; read the file to judge support.")
    bad = summary.get("value_not_found", 0) + summary.get("path_missing", 0)
    return 1 if bad else 0


def py_files(root: Path):
    for p in sorted(root.rglob("*.py")):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        yield p


def cmd_deadcode(args) -> int:
    root = Path(args.dir)
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    defined: list[tuple[str, Path, int]] = []
    used: set[str] = set()
    for p in py_files(root):
        try:
            tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError as exc:
            print(f"warn: cannot parse {p}: {exc.msg}", file=sys.stderr)
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if METRIC_NAME.search(node.name) and not node.name.startswith("test"):
                    defined.append((node.name, p, node.lineno))
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                used.add(node.id)
            elif isinstance(node, ast.Attribute):
                used.add(node.attr)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                used.add(node.value)  # registry keys, getattr strings
    findings = [(n, p, ln) for n, p, ln in defined if n not in used and not (n.startswith("__") and n.endswith("__"))]
    for n, p, ln in findings:
        print(f"{p}:{ln}: metric-like function {n!r} is defined but never referenced")
    print(f"deadcode: {len(findings)} lead(s) in {len(defined)} metric-like function(s)")
    return 1 if findings else 0


def cmd_normalize(args) -> int:
    root = Path(args.dir)
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    findings = 0
    for p in py_files(root):
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            code = line.split("#", 1)[0]
            if DIV_STAT.search(code) or DIV_METHOD.search(code):
                print(f"{p}:{i}: division by a statistic of model output: {line.strip()[:120]}")
                findings += 1
    print(f"normalize: {findings} lead(s); confirm each in context before calling it self-normalization")
    return 1 if findings else 0


def cmd_compare(args) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from comparison_audit import compare

    root = Path(args.root).resolve()
    if not root.is_dir():
        print("error: --root is not a directory", file=sys.stderr)
        return 2
    report = compare(Path(args.spec), root)
    payload = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    if args.out:
        try:
            with Path(args.out).open("x", encoding="utf-8") as output:
                output.write(payload + "\n")
        except (OSError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    print(payload)
    return int(report["status"] != "PASS")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Mechanical pre-checks for result-audit.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("evidence", help="claimed numbers versus cited result files")
    e.add_argument("claims")
    e.add_argument("--root", required=True)
    e.add_argument("--json", action="store_true")
    e.set_defaults(fn=cmd_evidence)
    d = sub.add_parser("deadcode", help="metric-like functions never referenced")
    d.add_argument("dir")
    d.set_defaults(fn=cmd_deadcode)
    n = sub.add_parser("normalize", help="division by statistics of model output")
    n.add_argument("dir")
    n.set_defaults(fn=cmd_normalize)
    c = sub.add_parser("compare", help="recompute paired accuracy or median and verify input provenance")
    c.add_argument("spec")
    c.add_argument("--root", required=True)
    c.add_argument("--out", help="save a new JSON report")
    c.set_defaults(fn=cmd_compare)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
