#!/usr/bin/env python3
"""Stage probe for investigating-anomalous-results (standard library only).

  python stage_probe.py FILE.csv [FILE2.csv ...] [--delimiter ,] [--max-cols 30]

For each CSV (one per pipeline stage: raw, cleaned, derived, result) print the row count, and for every
column: non-null count, null count, and for numeric columns min, mean and max; for text columns the number of
distinct values. When several files are given, a comparison table shows how row counts and per-column means
change from stage to stage, so a jump (a unit blow-up, a join that dropped rows) is visible at a glance.

It describes the data; it does not decide what is wrong. A big change may be expected.

Exit codes: 0 ok, 2 usage or file error.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

NULLS = {"", "na", "nan", "null", "none", "n/a", "-"}


def to_float(s: str):
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def profile(path: Path, delimiter: str):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=delimiter)
        try:
            header = next(reader)
        except StopIteration:
            raise ValueError("empty file")
        cols = {h: {"n": 0, "null": 0, "nums": [], "distinct": set()} for h in header}
        rows = 0
        for row in reader:
            if not row:
                continue
            rows += 1
            for h, v in zip(header, row):
                c = cols[h]
                if v.strip().lower() in NULLS:
                    c["null"] += 1
                    continue
                c["n"] += 1
                x = to_float(v)
                if x is not None:
                    c["nums"].append(x)
                if len(c["distinct"]) < 10000:
                    c["distinct"].add(v)
    out = {}
    for h, c in cols.items():
        numeric = c["n"] > 0 and len(c["nums"]) == c["n"]
        out[h] = {
            "n": c["n"], "null": c["null"], "numeric": numeric,
            "min": min(c["nums"]) if numeric else None,
            "max": max(c["nums"]) if numeric else None,
            "mean": (sum(c["nums"]) / len(c["nums"])) if numeric else None,
            "distinct": len(c["distinct"]),
        }
    return rows, out


def fmt(x):
    if x is None:
        return "-"
    if isinstance(x, float):
        return f"{x:.4g}"
    return str(x)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Profile CSV files stage by stage.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--max-cols", type=int, default=30)
    args = ap.parse_args(argv)

    profiles = []
    for name in args.files:
        p = Path(name)
        if not p.is_file():
            print(f"error: no such file: {p}", file=sys.stderr)
            return 2
        try:
            rows, prof = profile(p, args.delimiter)
        except (ValueError, csv.Error, UnicodeDecodeError) as exc:
            print(f"error: cannot read {p}: {exc}", file=sys.stderr)
            return 2
        profiles.append((p.name, rows, prof))
        print(f"== {p.name}: {rows} rows, {len(prof)} columns")
        for i, (h, s) in enumerate(prof.items()):
            if i >= args.max_cols:
                print(f"   ... {len(prof) - args.max_cols} more column(s)")
                break
            if s["numeric"]:
                print(f"   {h}: n={s['n']} null={s['null']} min={fmt(s['min'])} mean={fmt(s['mean'])} max={fmt(s['max'])}")
            else:
                print(f"   {h}: n={s['n']} null={s['null']} distinct={s['distinct']}")

    if len(profiles) > 1:
        print("\n== stage comparison (rows, then mean of columns present in every file)")
        print("   rows: " + "  ->  ".join(f"{n}:{r}" for n, r, _ in profiles))
        common = [h for h in profiles[0][2] if all(h in p[2] for p in profiles) and all(p[2][h]["numeric"] for p in profiles)]
        for h in common[: args.max_cols]:
            means = [p[2][h]["mean"] for p in profiles]
            flag = ""
            nz = [abs(m) for m in means if m]
            if nz and max(nz) / min(nz) > 10:
                flag = "   <- changes by more than 10x between stages"
            print(f"   {h}: " + "  ->  ".join(fmt(m) for m in means) + flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
