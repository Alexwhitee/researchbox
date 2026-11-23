#!/usr/bin/env python3
"""Prepare the structured input for a semantic citation-alignment check.

Deterministic part only: it finds every citation in a LaTeX file, the sentence that contains
it, and the evidence available for the cited paper (BibTeX fields, optional local PDF excerpt).
It makes NO judgement and edits NO text; the host agent reads the JSON and judges each citation
(see references/alignment-check.md). Missing evidence is recorded, never filled in.

  python prepare_alignment.py --work-dir <dir with .tex and .bib> [--tex name.tex] [--bib name.bib]
                              [--out alignment_input.json] [--max-pdf-pages 2]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bib_utils import extract_pdf_text, find_pdf_for_entry, parse_bib_file  # noqa: E402
from paragraph_analyzer import parse_latex_document  # noqa: E402

CITE_COMMANDS = ["cite", "citep", "citet", "citealp", "citeauthor", "Cite", "Citet", "parencite", "textcite", "autocite"]
ABSTRACT_LIMIT = 2000
PDF_LIMIT = 3000


def _truncate(text: str, limit: int) -> str:
    t = " ".join(str(text or "").split())
    return t if len(t) <= limit else t[:limit].rstrip() + " ...(truncated)"


def _named(work_dir: Path, name: str, suffix: str) -> Optional[Path]:
    """Resolve a user-given file name that must live directly inside work_dir."""
    raw = Path(name)
    if raw.is_absolute() or raw.name != name:
        raise SystemExit(f"error: give a file name inside work-dir, not a path: {name}")
    cand = work_dir / (name if name.lower().endswith(suffix) else name + suffix)
    return cand if cand.exists() else None


def find_tex(work_dir: Path, name: Optional[str]) -> Optional[Path]:
    if name:
        return _named(work_dir, name, ".tex")
    reviews = sorted(work_dir.glob("*_review.tex"))
    if reviews:
        return reviews[0]
    texs = sorted(work_dir.glob("*.tex"))
    return texs[0] if texs else None


def find_bib(work_dir: Path, name: Optional[str], tex: Path) -> Optional[Path]:
    if name:
        return _named(work_dir, name, ".bib")
    same = tex.with_suffix(".bib")
    if same.exists():
        return same
    stem = tex.stem
    if stem.endswith("_review"):
        trimmed = work_dir / (stem[: -len("_review")] + ".bib")
        if trimmed.exists():
            return trimmed
    bibs = sorted(work_dir.glob("*.bib"))
    return bibs[0] if bibs else None


def build_input(work_dir: Path, tex: Path, bib: Path, max_pdf_pages: int) -> Dict[str, Any]:
    warnings: List[str] = []
    doc = parse_latex_document(tex, citation_commands=CITE_COMMANDS)
    entries = parse_bib_file(bib)

    papers: Dict[str, Dict[str, Any]] = {}
    for key in sorted({c.bibkey for c in doc.citations}):
        entry = entries.get(key)
        if not entry:
            papers[key] = {"bibkey": key, "missing_in_bib": True, "evidence": "none"}
            continue
        abstract = _truncate(entry.get("abstract", ""), ABSTRACT_LIMIT)
        paper: Dict[str, Any] = {
            "bibkey": key,
            "missing_in_bib": False,
            "title": entry.get("title", ""),
            "author": entry.get("author", ""),
            "year": entry.get("year", ""),
            "venue": entry.get("journal", "") or entry.get("booktitle", ""),
            "doi": entry.get("doi", "") or "",
            "abstract": abstract,
        }
        excerpt = ""
        pdf = find_pdf_for_entry(entry, base_dir=work_dir)
        if pdf is not None:
            excerpt = extract_pdf_text(pdf, max_pages=max_pdf_pages, warnings=warnings)
            if excerpt:
                paper["pdf_path"] = str(pdf)
                paper["pdf_excerpt"] = _truncate(excerpt, PDF_LIMIT)
        # Evidence level tells the judge how much it may conclude: a title alone is not
        # enough to call a sentence supported.
        paper["evidence"] = "pdf_excerpt" if excerpt else ("abstract" if abstract else "title_only")
        papers[key] = paper

    citations = [
        {
            "bibkey": c.bibkey,
            "line_number": c.line_number,
            "paragraph_index": c.paragraph_index,
            "cite_command": c.cite_command,
            "sentence": c.sentence,
        }
        for c in sorted(doc.citations, key=lambda c: (c.line_number, c.paragraph_index, c.bibkey))
    ]
    missing = [k for k, p in papers.items() if p.get("missing_in_bib")]
    if missing:
        warnings.append("cited but missing from the .bib (candidate fake_citation): " + ", ".join(missing))
    thin = [k for k, p in papers.items() if p.get("evidence") == "title_only"]
    if thin:
        warnings.append("no abstract or PDF excerpt, so verdicts for these must stay cannot_check: " + ", ".join(thin))

    return {
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "tex": tex.name,
        "bib": bib.name,
        "stats": {
            "citations": len(citations),
            "unique_bibkeys": len(papers),
            "missing_in_bib": len(missing),
            "title_only_evidence": len(thin),
        },
        "warnings": warnings,
        "citations": citations,
        "papers": papers,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Prepare structured input for a semantic citation-alignment check.")
    ap.add_argument("--work-dir", required=True, type=Path, help="directory containing the .tex and .bib")
    ap.add_argument("--tex", help="tex file name inside work-dir (default: *_review.tex, else the first .tex)")
    ap.add_argument("--bib", help="bib file name inside work-dir (default: same stem, else the first .bib)")
    ap.add_argument("--out", type=Path, default=None, help="output JSON (default: <work-dir>/alignment_input.json)")
    ap.add_argument("--max-pdf-pages", type=int, default=2)
    args = ap.parse_args()

    work_dir = args.work_dir.resolve()
    if not work_dir.is_dir():
        print(f"error: not a directory: {work_dir}", file=sys.stderr)
        return 2
    tex = find_tex(work_dir, args.tex)
    if tex is None:
        print("error: no .tex file found", file=sys.stderr)
        return 2
    bib = find_bib(work_dir, args.bib, tex)
    if bib is None:
        print("error: no .bib file found", file=sys.stderr)
        return 2

    payload = build_input(work_dir, tex, bib, args.max_pdf_pages)
    out = args.out or (work_dir / "alignment_input.json")
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    s = payload["stats"]
    print(
        f"wrote {out}: {s['citations']} citations, {s['unique_bibkeys']} bibkeys, "
        f"{s['missing_in_bib']} missing from .bib, {s['title_only_evidence']} with title-only evidence"
    )
    for w in payload["warnings"]:
        print(f"  warning: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
