#!/usr/bin/env python3
"""Turn a search bundle into an auditable literature pool table.

  python scripts/pool_table.py BUNDLE_DIR [--out-dir DIR] [--verification-log FILE]
                               [--min-year Y] [--max-year Y] [--only-verified]

BUNDLE_DIR is the output of ``scripts/pool/search_runner.py run`` (manifest.json plus
candidates_deduped.jsonl and provenance.jsonl). Writes into --out-dir (default: BUNDLE_DIR):

  literature_pool.csv   one row per paper: pool_id, title, authors, year, venue, doi, arxiv,
                        sources (providers that returned it), queries (query ids that found
                        it), retrieved (always yes: a pool row exists only if an API
                        returned it), verification_status, paper_id
  literature_pool.md    the same table for reading
  papers.json           the papers in the format scripts/cite/verify_paper.py and
                        scripts/cite/audit_no_hallucination.py read

verification_status comes from a verification log written by scripts/cite/verify_paper.py
(``batch``). Without a log every row is ``unchecked``: retrieved from an API, identity not
cross-checked. Nothing here changes the bundle; it only reads it.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE / "cite"))

from utils import paper_id_hash  # noqa: E402  (scripts/cite/utils.py)

STATUS_OK = {"VERIFIED", "LIKELY_REAL"}


def read_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                value = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(value, dict):
                rows.append(value)
    return rows


def load_verification(path: Path | None) -> dict[str, str]:
    """paper_id -> verdict, last write wins (same rule as the audit script)."""
    out: dict[str, str] = {}
    if path is None:
        return out
    for rec in read_jsonl(path):
        if rec.get("event") == "verification" and rec.get("paper_id"):
            out[rec["paper_id"]] = str(rec.get("verdict") or "UNVERIFIED")
    return out


def venue_of(rec: dict) -> str:
    pub = rec.get("publication") or {}
    for key in ("venue", "journal", "source"):
        value = pub.get(key) or rec.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, dict) and value.get("display_name"):
            return str(value["display_name"])
    return ""


def build_rows(bundle: Path, verdicts: dict[str, str]) -> list[dict]:
    cands = read_jsonl(bundle / "candidates_deduped.jsonl")
    prov = read_jsonl(bundle / "provenance.jsonl")
    sources: dict[str, set[str]] = {}
    queries: dict[str, set[str]] = {}
    for p in prov:
        rid = p.get("record_id")
        if not rid:
            continue
        if p.get("provider"):
            sources.setdefault(rid, set()).add(str(p["provider"]))
        for q in p.get("query_matches") or ([p["query_id"]] if p.get("query_id") else []):
            queries.setdefault(rid, set()).add(str(q))
    rows: list[dict] = []
    for i, rec in enumerate(cands, 1):
        ids = rec.get("identifiers") or {}
        doi = ids.get("doi") or rec.get("doi") or ""
        authors = [a for a in (rec.get("authors") or []) if isinstance(a, str)]
        paper = {"title": rec.get("title") or "", "authors": authors, "year": rec.get("year"), "doi": doi}
        pid = paper_id_hash(paper)
        rid = rec.get("record_id") or rec.get("id") or ""
        rows.append(
            {
                "pool_id": f"P{i:04d}",
                "title": paper["title"],
                "authors": "; ".join(authors),
                "year": rec.get("year") or "",
                "venue": venue_of(rec),
                "doi": doi,
                "arxiv": ids.get("arxiv") or rec.get("arxiv_id") or "",
                "sources": ",".join(sorted(sources.get(rid, set()) or set(rec.get("sources") or []))),
                "queries": ",".join(sorted(queries.get(rid, set()) or set(rec.get("query_matches") or []))),
                "retrieved": "yes",
                "verification_status": verdicts.get(pid, "unchecked"),
                "paper_id": pid,
                "_paper": {**paper, "venue": venue_of(rec), "source_apis": sorted(sources.get(rid, set()))},
            }
        )
    return rows


COLUMNS = ["pool_id", "title", "authors", "year", "venue", "doi", "arxiv", "sources", "queries",
           "retrieved", "verification_status", "paper_id"]


def md_cell(text: object, limit: int = 90) -> str:
    s = str(text).replace("|", "\\|").replace("\n", " ")
    return s if len(s) <= limit else s[: limit - 1] + "…"


def write_outputs(rows: list[dict], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "literature_pool.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    lines = ["# Literature pool", "", f"{len(rows)} papers. `unchecked` means retrieved from an API but identity not cross-checked.", "",
             "| " + " | ".join(COLUMNS[:-1]) + " |", "|" + "---|" * (len(COLUMNS) - 1)]
    for r in rows:
        lines.append("| " + " | ".join(md_cell(r[c], 60 if c == "title" else 40) for c in COLUMNS[:-1]) + " |")
    (out_dir / "literature_pool.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / "papers.json").write_text(
        json.dumps({"papers": [r["_paper"] for r in rows]}, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Render a search bundle as an auditable literature pool table")
    ap.add_argument("bundle")
    ap.add_argument("--out-dir")
    ap.add_argument("--verification-log")
    ap.add_argument("--min-year", type=int)
    ap.add_argument("--max-year", type=int)
    ap.add_argument("--only-verified", action="store_true", help="keep only VERIFIED and LIKELY_REAL rows")
    args = ap.parse_args()

    bundle = Path(args.bundle)
    if not (bundle / "candidates_deduped.jsonl").exists():
        print(f"error: {bundle} has no candidates_deduped.jsonl (run scripts/pool/search_runner.py run first)", file=sys.stderr)
        return 2
    log = Path(args.verification_log) if args.verification_log else None
    if log is not None and not log.exists():
        print(f"error: verification log not found: {log}", file=sys.stderr)
        return 2
    rows = build_rows(bundle, load_verification(log))
    if args.min_year is not None:
        rows = [r for r in rows if r["year"] != "" and int(r["year"]) >= args.min_year]
    if args.max_year is not None:
        rows = [r for r in rows if r["year"] != "" and int(r["year"]) <= args.max_year]
    if args.only_verified:
        rows = [r for r in rows if r["verification_status"] in STATUS_OK]
    write_outputs(rows, Path(args.out_dir) if args.out_dir else bundle)
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["verification_status"]] = counts.get(r["verification_status"], 0) + 1
    print(f"{len(rows)} papers; verification: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
