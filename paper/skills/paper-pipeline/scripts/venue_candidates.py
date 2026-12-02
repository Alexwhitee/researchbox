#!/usr/bin/env python3
"""Assemble an evidence-first shortlist from supplied submission-channel observations."""

import argparse
from datetime import date
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit


SOURCE_STATES = {"verified", "no_match", "unverified"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(fields, key):
    value = fields.get(key)
    require(isinstance(value, str) and value.strip(), f"missing {key}")
    return value.strip()


def source(record, field):
    require(isinstance(record, dict) and record.get("status") in SOURCE_STATES, f"invalid {field} status")
    if record["status"] == "verified":
        url = urlsplit(text(record, "url"))
        require(url.scheme in ("http", "https") and url.hostname, f"invalid {field} URL")
        date.fromisoformat(text(record, "date"))
    else:
        text(record, "reason")
    return record


def shortlist(data):
    require(isinstance(data, dict), "input must be an object")
    profile = data.get("profile")
    require(isinstance(profile, dict) and isinstance(data.get("venues"), list), "profile and venues are required")
    for name in ("topic", "contribution"):
        text(profile, name)
    search = source(data.get("search"), "search")
    require(data["venues"] or search["status"] != "verified", "completed search with no results must use no_match")
    checked, seen = [], set()
    for row in data["venues"]:
        require(isinstance(row, dict), "venue must be an object")
        kind, name, identity = (text(row, field) for field in ("kind", "name", "identity"))
        edition = text(row, "edition") if kind == "conference" else ""
        section = text(row, "track" if kind == "conference" else "article_type")
        require(kind in ("conference", "journal"), "kind must be conference or journal")
        key = kind, identity.casefold(), edition.casefold(), section.casefold()
        require(key not in seen, f"duplicate venue edition or track: {name} {edition} {section}")
        seen.add(key)
        scope = source(row.get("official"), "official scope")
        require(scope["status"] != "no_match", "unavailable official source must use unverified")
        precedents = source(row.get("precedents"), "precedents")
        if precedents["status"] == "verified":
            papers = precedents.get("papers")
            require(isinstance(papers, list) and papers, "verified precedents require papers")
            for paper in papers:
                url = urlsplit(text(paper, "url"))
                require(url.scheme in ("http", "https") and url.hostname, "invalid precedent URL")
                text(paper, "title")
        fit = text(row, "fit")
        require(fit in ("match", "mismatch", "uncertain"), "invalid fit")
        require(scope["status"] == "verified" or fit == "uncertain", "official scope needed to confirm fit or mismatch")
        if fit != "uncertain":
            text(scope, "summary")
        text(row, "reason")
        historical = row.get("historical", False)
        require(type(historical) is bool, "historical must be true or false")
        pending = [name for name, evidence in (("official_scope", scope), ("precedents", precedents))
                   if evidence["status"] == "unverified"]
        if kind == "journal":
            metadata = source(row.get("journal_metadata", {"status": "unverified", "reason": "not checked"}), "journal metadata")
            if metadata["status"] == "verified":
                require(any(isinstance(metadata.get(key), str) and metadata[key].strip() for key in ("fees", "indexing")),
                        "verified journal metadata requires fees or indexing evidence")
            if metadata["status"] == "unverified":
                pending.append("journal_metadata")
            row = {**row, "journal_metadata": metadata}
        if historical:
            status = "historical"
        elif fit == "mismatch":
            status = "excluded"
        elif fit == "match" and precedents["status"] == "verified":
            status = "supported"
        elif fit == "match" or precedents["status"] == "verified":
            status = "provisional"
        else:
            status = "unresolved"
        checked.append({**row, "status": status, "pending": pending})
    active = [row for row in checked if row["status"] in ("supported", "provisional")]
    # Prioritize evidence quality across all venues, then conferences within the same evidence class.
    active.sort(key=lambda row: (row["status"] != "supported", row["kind"] != "conference"))
    candidates = active[:5]
    if len(candidates) == 5 and all(row["kind"] == "conference" for row in candidates):
        journal = next((row for row in active[5:] if row["kind"] == "journal"
                        and row["status"] == candidates[-1]["status"]), None)
        if journal is not None:
            candidates[-1] = journal
    return {"profile": profile, "search": search, "candidates": candidates, "reviewed": checked}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = shortlist(json.loads(args.input.read_text(encoding="utf-8-sig")))
    except (AttributeError, OSError, TypeError, ValueError) as exc:
        print(f"venue candidates: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
