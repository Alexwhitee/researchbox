#!/usr/bin/env python3
"""Build a research comparison CSV from evidence extracted from papers."""

import argparse
import csv
import json
from pathlib import Path
import sys


SETUP = ("task", "dataset_version", "split", "baseline", "metric", "unit", "resources")
FIELDS = ("work_id", "paper_ids", "citation", "read_scope", *SETUP, "result", "code_status",
          "source_locations", "comparison", "notes")


def compact(items):
    return " | ".join(dict.fromkeys(items))


def build(rows):
    works = {}
    for number, raw in enumerate(rows, 1):
        if not isinstance(raw, dict) or any(not isinstance(value, str) for value in raw.values()):
            raise ValueError(f"row {number}: expected an object with string fields")
        row = {key: value.strip() for key, value in raw.items()}
        for key in ("paper_id", "title", "version", "read_scope", "source"):
            if not row.get(key):
                raise ValueError(f"row {number}: missing {key}")
        if row["version"] not in ("preprint", "published", "unknown") or row["read_scope"] not in ("abstract", "full_text"):
            raise ValueError(f"row {number}: invalid version or read_scope")
        works.setdefault(row.get("work_id") or row["paper_id"], []).append(row)
    if not works:
        raise ValueError("no comparison rows")

    output = []
    for work_id, records in works.items():
        canonical = next((row for row in records if row["version"] == "published"), records[0])
        by_setup = {}
        for record in records:
            setup = tuple(record.get(key, "") for key in SETUP)
            # Abstract snippets and incomplete setups cannot prove that two values measure the same thing.
            same_measurement = all(setup) and record["read_scope"] == "full_text" and record.get("locator")
            key = setup if same_measurement else (record["paper_id"], len(by_setup), *setup)
            by_setup.setdefault(key, []).append(record)
        for versions in by_setup.values():
            by_result = {}
            for record in versions:
                by_result.setdefault(record.get("result", ""), []).append(record)
            conflict = len(by_result) > 1
            for result, evidence in by_result.items():
                row = evidence[0]
                setup = {field: row.get(field, "") for field in SETUP}
                known = all(setup.values()) and row["read_scope"] == "full_text" and row.get("locator") and result
                reasons = [record["noncomparable_reason"] for record in evidence if record.get("noncomparable_reason")]
                if conflict:
                    reasons.insert(0, "same setup reports different values")
                reason = compact(reasons)
                comparison = "unresolved_conflict" if conflict else ("check_against_same_setup" if known and not reason else "not_comparable")
                notes = compact([item for item in (reason, "" if known else "missing setup, result, or full-text locator") if item])
                output.append({
                    "work_id": work_id, "paper_ids": compact([record["paper_id"] for record in evidence]),
                    "citation": f"{canonical['title']} ({canonical['version']}) {canonical['source']}",
                    "read_scope": row["read_scope"], **setup, "result": result,
                    "code_status": compact([record.get("code_status") or "unchecked" for record in evidence]),
                    "source_locations": compact([f"{record['source']} {record.get('locator', '')}".strip() for record in evidence]),
                    "comparison": comparison, "notes": notes,
                })
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        with args.input.open(encoding="utf-8-sig") as handle:
            rows = build(json.loads(line) for line in handle if line.strip())
        with args.output.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, ValueError) as exc:
        print(f"comparison table: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
