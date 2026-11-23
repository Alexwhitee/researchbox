#!/usr/bin/env python3
"""Convert a DeepXiv export to ResearchBox candidate JSONL without network access."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ARXIV_ID = re.compile(r"(?:\d{4}\.\d{4,5}|[A-Za-z][\w.-]*/\d{7})(?:v\d+)?")


def candidates(payload: object, source: Path) -> list[dict]:
    if not isinstance(payload, dict):
        raise ValueError("expected a JSON object with result or references")
    formats = [key for key in ("result", "references") if key in payload]
    if len(formats) != 1 or not isinstance(payload[formats[0]], list):
        raise ValueError("expected exactly one result or references array")
    key = formats[0]
    provider = "deepxiv-search" if key == "result" else "deepxiv-report"
    imported = []
    for number, row in enumerate(payload[key], 1):
        title = row.get("title") if isinstance(row, dict) else None
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"{key} record {number}: a non-empty title is required")

        arxiv_id = str(row.get("arxiv_id") or "").strip()
        arxiv_id = arxiv_id.removeprefix("arXiv:").removeprefix("arxiv:")
        arxiv_id = arxiv_id if ARXIV_ID.fullmatch(arxiv_id) else ""
        date = re.match(r"^\d{4}\b", str(row.get("publish_at") or row.get("date") or row.get("year") or ""))
        section_contents = row.get("section_contents")
        section_names = list(section_contents) if isinstance(section_contents, dict) else []
        imported.append({
            "id": f"arxiv:{arxiv_id}" if arxiv_id else f"{source.name}:{key}:{number}",
            "title": title.strip(),
            "year": date.group() if date else "",
            "authors": row.get("authors") or [],
            "abstract": row.get("abstract") if isinstance(row.get("abstract"), str) else "",
            "url": f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else "",
            "evidence_depth": "metadata-only",
            "do_not_cite": True,
            "quality_warnings": ["Verify the identifier and inspect the original paper before citing this candidate."],
            "provenance": {
                "provider": provider,
                "file": str(source),
                "record": number,
                "label": row.get("label"),
                "section_names": section_names,
            },
        })
    return imported


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="DeepXiv search JSON or a saved report cache/evidence.json")
    parser.add_argument("--output", required=True, type=Path, help="new candidate JSONL file")
    args = parser.parse_args()
    try:
        rows = candidates(json.loads(args.source.read_text(encoding="utf-8-sig")), args.source)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        output = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(output)
    except (OSError, ValueError) as exc:
        print(f"DeepXiv import failed: {exc}", file=sys.stderr)
        return 1
    print(f"Imported {len(rows)} candidates for verification: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
