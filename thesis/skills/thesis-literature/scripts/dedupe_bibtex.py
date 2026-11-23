# -*- coding: utf-8 -*-
"""Merge multiple .bib files and drop duplicate entries.

An entry is a duplicate of an earlier one when ANY of these match:
  1) same DOI (normalized: lower case, https://doi.org/ prefix removed)
  2) same normalized title + year (weak; every drop is listed so it can be reviewed)

First-seen entry wins. @string / @preamble / @comment blocks are always kept.
A different entry that reuses an already used citation key is kept but reported,
because two entries with one key break \\cite{}.

No network access. Stdlib only.  Usage:
  python dedupe_bibtex.py a.bib b.bib -o merged.bib
  python dedupe_bibtex.py a.bib b.bib --dry-run
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NON_ENTRY = {"string", "preamble", "comment"}


def split_entries(text: str) -> list[str]:
    text = text.strip()
    if not text:
        return []
    parts = re.split(r"(?m)^(?=@)", text)
    return [p.strip() for p in parts if p.strip().startswith("@")]


def entry_type_and_key(block: str) -> tuple[str, str]:
    m = re.match(r"@\s*([A-Za-z]+)\s*[{(]\s*([^,\s{}]*)", block)
    if not m:
        return ("", "")
    return (m.group(1).lower(), m.group(2))


def field_value(block: str, name: str) -> str | None:
    """Read a field value delimited by balanced braces or double quotes."""
    m = re.search(rf"(?im)^\s*{name}\s*=\s*", block) or re.search(
        rf"(?i)[,{{]\s*{name}\s*=\s*", block
    )
    if not m:
        return None
    i = m.end()
    if i >= len(block):
        return None
    if block[i] == "{":
        depth, j = 0, i
        while j < len(block):
            if block[j] == "{":
                depth += 1
            elif block[j] == "}":
                depth -= 1
                if depth == 0:
                    return block[i + 1 : j].strip()
            j += 1
        return None
    if block[i] == '"':
        j = block.find('"', i + 1)
        return block[i + 1 : j].strip() if j != -1 else None
    m2 = re.match(r"[^,}\s]+", block[i:])
    return m2.group(0) if m2 else None


def normalize_doi(raw: str | None) -> str | None:
    if not raw:
        return None
    s = raw.strip().lower()
    s = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", s)
    s = s.strip().rstrip(".,;)")
    return s or None


def normalize_title(raw: str | None) -> str:
    if not raw:
        return ""
    s = re.sub(r"\\[a-zA-Z]+\s*", "", raw.lower())  # drop LaTeX commands like \emph
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"[^\w\u4e00-\u9fff\s]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def entry_keys(block: str) -> tuple[str | None, str | None]:
    """Return (doi key, title+year key); either may be None."""
    doi = normalize_doi(field_value(block, "doi"))
    title = normalize_title(field_value(block, "title"))
    year_raw = field_value(block, "year") or field_value(block, "date") or ""
    m = re.search(r"\b(1[5-9]|20)\d{2}\b", year_raw)
    year = m.group(0) if m else year_raw.strip()[:4]
    ty = f"{title}|{year}" if title else None
    return doi, ty


def merge_dedupe(files: list[Path]) -> tuple[str, int, list[str], list[str]]:
    seen_doi: dict[str, str] = {}
    seen_ty: dict[str, str] = {}
    seen_key: dict[str, str] = {}
    out: list[str] = []
    total = 0
    dropped: list[str] = []
    key_clashes: list[str] = []
    for path in files:
        raw = path.read_text(encoding="utf-8", errors="replace")
        for block in split_entries(raw):
            etype, ckey = entry_type_and_key(block)
            if etype in NON_ENTRY:
                out.append(block.rstrip() + "\n")
                continue
            total += 1
            doi, ty = entry_keys(block)
            twin = (seen_doi.get(doi) if doi else None) or (seen_ty.get(ty) if ty else None)
            if twin:
                why = "same DOI" if doi and doi in seen_doi else "same title+year"
                dropped.append(f"{ckey} ({path.name}) dropped: {why} as {twin}")
                continue
            if ckey in seen_key:
                key_clashes.append(f"citation key '{ckey}' reused by a different entry ({path.name}); rename one")
            else:
                seen_key[ckey] = path.name
            if doi:
                seen_doi[doi] = ckey
            if ty:
                seen_ty[ty] = ckey
            out.append(block.rstrip() + "\n")
    merged = "\n".join(out)
    return merged, total, dropped, key_clashes


def main() -> int:
    parser = argparse.ArgumentParser(description="Merge BibTeX files and remove duplicates.")
    parser.add_argument("bib_files", nargs="+", type=Path, help="Input .bib files (first-seen entry wins)")
    parser.add_argument("-o", "--output", type=Path, help="Output .bib path (required unless --dry-run)")
    parser.add_argument("--dry-run", action="store_true", help="Report only, write nothing")
    args = parser.parse_args()
    if not args.dry_run and not args.output:
        parser.error("-o/--output is required unless --dry-run is given")
    for p in args.bib_files:
        if not p.is_file():
            print(f"Error: not a file: {p}", file=sys.stderr)
            return 1
    merged, total, dropped, clashes = merge_dedupe(args.bib_files)
    for line in dropped:
        print("  " + line)
    for line in clashes:
        print("  WARNING " + line)
    kept = total - len(dropped)
    if args.dry_run:
        print(f"entries_read={total} duplicates_dropped={len(dropped)} kept={kept}")
        return 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(merged if merged.endswith("\n") or not merged else merged + "\n", encoding="utf-8")
    print(f"Wrote {args.output} (kept {kept} of {total} entries, dropped {len(dropped)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
