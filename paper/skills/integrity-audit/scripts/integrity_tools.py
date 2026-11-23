#!/usr/bin/env python3
"""Claim ledger tools for integrity-audit (standard library only).

Subcommands
  extract   FILE...            candidate claim sentences -> claims ledger CSV
  validate  LEDGER.csv         reject verdicts that lack evidence; optional quote check
  numbers   FILE...            numbers in abstract/intro/conclusion absent from the body
  reuse     DRAFT --against F  shared word runs between a draft and texts you supply

All of these are lexical aids. They never decide that a claim is true, supported,
original or reproducible: that judgment stays with the reviewer and the author.

Exit codes: 0 clean, 1 findings, 2 usage or file error.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

FIELDS = [
    "claim_id", "file", "line", "section", "kind", "high_impact", "text",
    "cite_keys", "read_scope", "source_file", "source_version",
    "verdict", "evidence_pointer", "evidence_quote", "notes",
]
VERDICTS = {"supported", "partial", "unsupported", "cannot-check", "not-a-claim"}
READ_SCOPES = {"full-text", "abstract-only", "metadata-only", "own-results", "none"}
HEADLINE = ("abstract", "introduction", "intro", "conclusion", "summary")

LATEX_CITE = re.compile(
    r"\\(?:cite|citep|citet|citealp|citeauthor|citeyear|parencite|textcite|autocite|footcite)"
    r"\*?(?:\[[^\]]*\])*\{([^}]*)\}"
)
PANDOC_CITE = re.compile(r"\[(@[^\]]+)\]")
NUMERIC_CITE = re.compile(r"\[\d+(?:\s*[,\u2013-]\s*\d+)*\]")
AUTHOR_YEAR = re.compile(r"\([A-Z][A-Za-z\-]+(?: et al\.| and [A-Z][A-Za-z\-]+)?,? (?:19|20)\d\d[a-z]?\)")
PLACEHOLDER = re.compile(r"\[CITE:([^\]]*)\]")

NUMERIC = re.compile(
    r"\d+(?:\.\d+)?\s?%|\bp\s*[<=>\u2264]\s*0?\.\d+|\bN\s*=\s*\d+|"
    r"\d+(?:\.\d+)?\s?(?:x|\u00d7|-fold|times)\b|\b\d+\.\d+\b",
    re.IGNORECASE,
)
CAUSAL = re.compile(r"\b(?:causes?|caused|leads? to|led to|results? in|due to|because|drives?|driven by)\b", re.I)
STRENGTH = re.compile(
    r"\b(?:first|novel|state-of-the-art|sota|outperform\w*|significant\w*|always|never|"
    r"prove[sd]?|demonstrate[sd]?|establish\w*|guarantee\w*|solve[sd]?|eliminate[sd]?)\b",
    re.I,
)
DEFINITION = re.compile(r"\b(?:refers to|is defined as|we define|for the purposes of)\b", re.I)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[\\(])")
SECTION_TEX = re.compile(r"\\(?:section|subsection|subsubsection|chapter)\*?\{([^}]*)\}")
SECTION_MD = re.compile(r"^#{1,4}\s+(.*\S)")
NUM_TOKEN = re.compile(r"\d+(?:\.\d+)?%?")


# ------------------------------------------------------------------ text prep

def strip_comment(line: str) -> str:
    return re.sub(r"(?<!\\)%.*$", "", line)


def prep_line(line: str) -> str:
    """Replace citations with [CITE:keys] placeholders and drop LaTeX noise."""
    line = strip_comment(line)
    line = LATEX_CITE.sub(lambda m: "[CITE:" + m.group(1).replace(" ", "") + "]", line)
    line = PANDOC_CITE.sub(lambda m: "[CITE:" + m.group(1).replace(" ", "") + "]", line)
    line = re.sub(r"\\(?:ref|eqref|autoref|cref|Cref)\{[^}]*\}", "REF", line)
    line = re.sub(r"\\label\{[^}]*\}", "", line)
    line = line.replace("\\%", "%").replace("~", " ")
    line = re.sub(r"\\(?:textbf|textit|emph|textrm|texttt|mbox)\{([^}]*)\}", r"\1", line)
    return line


def clean_words_line(line: str) -> str:
    """Aggressive normalisation used by `reuse`: prose words only."""
    line = strip_comment(line)
    line = LATEX_CITE.sub(" ", line)
    line = PANDOC_CITE.sub(" ", line)
    line = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", line)
    line = re.sub(r"[{}$~\\]", " ", line)
    return line


def read_text(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def is_latex(path: Path) -> bool:
    return path.suffix.lower() == ".tex"


def paragraphs(path: Path):
    """Yield (section, [(line_no, text)]) paragraphs, tracking the current section."""
    section = ""
    para: list[tuple[int, str]] = []
    in_abstract = False
    in_bib = False
    for no, raw in enumerate(read_text(path), 1):
        stripped = raw.strip()
        if re.search(r"\\begin\{abstract\}", raw):
            in_abstract, section = True, "abstract"
            continue
        if re.search(r"\\end\{abstract\}", raw):
            in_abstract = False
            if para:
                yield section, para
                para = []
            continue
        if re.search(r"\\begin\{thebibliography\}|\\bibliography\{|\\printbibliography", raw):
            in_bib = True
        m = SECTION_TEX.search(raw) if is_latex(path) else SECTION_MD.match(stripped)
        if m and not in_abstract:
            if para:
                yield section, para
                para = []
            section = m.group(1).strip().lower()
            in_bib = in_bib and "reference" in section
            if "reference" in section or "bibliograph" in section:
                in_bib = True
            continue
        if in_bib:
            continue
        if not stripped or stripped.startswith(("\\begin", "\\end", "\\caption", "|", "```")):
            if para:
                yield section, para
                para = []
            continue
        para.append((no, prep_line(raw)))
    if para:
        yield section, para


def sentences(para: list[tuple[int, str]]):
    text, offsets = "", []
    for no, t in para:
        offsets.append((len(text), no))
        text += t.strip() + " "
    pos = 0
    for sent in SENT_SPLIT.split(text.strip()):
        idx = text.find(sent, pos)
        pos = max(idx, pos) + len(sent)
        line = para[0][0]
        for off, no in offsets:
            if off <= idx:
                line = no
        yield line, sent.strip()


# -------------------------------------------------------------------- extract

def classify(sent: str):
    kinds, keys = [], []
    for m in PLACEHOLDER.finditer(sent):
        keys += [k for k in re.split(r"[;,]", m.group(1)) if k]
    if NUMERIC_CITE.search(sent) or AUTHOR_YEAR.search(sent):
        kinds.append("cited")
    if keys:
        kinds.append("cited")
    if NUMERIC.search(sent):
        kinds.append("numeric")
    if CAUSAL.search(sent):
        kinds.append("causal")
    if STRENGTH.search(sent):
        kinds.append("strength")
    return list(dict.fromkeys(kinds)), list(dict.fromkeys(keys))


def cmd_extract(args) -> int:
    rows = []
    for f in args.files:
        path = Path(f)
        if not path.is_file():
            print(f"error: no such file: {f}", file=sys.stderr)
            return 2
        for section, para in paragraphs(path):
            for line, sent in sentences(para):
                if len(sent.split()) < 4 or DEFINITION.search(sent):
                    continue
                kinds, keys = classify(sent)
                if not kinds:
                    continue
                headline = any(h in section for h in HEADLINE)
                high = headline or bool({"numeric", "causal"} & set(kinds))
                rows.append({
                    "file": path.name, "line": line, "section": section or "(none)",
                    "kind": "|".join(kinds), "high_impact": "Y" if high else "N",
                    "text": sent, "cite_keys": ";".join(keys),
                })
    for i, r in enumerate(rows, 1):
        r["claim_id"] = f"C{i:03d}"
    out = open(args.out, "w", encoding="utf-8", newline="") if args.out else sys.stdout
    w = csv.DictWriter(out, fieldnames=FIELDS, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    if args.out:
        out.close()
    hi = sum(1 for r in rows if r["high_impact"] == "Y")
    print(f"extracted {len(rows)} candidate claims ({hi} high-impact). "
          "Lexical candidates only: read the paper for uncited qualitative claims.", file=sys.stderr)
    return 0


# ------------------------------------------------------------------- validate

def norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[\u2018\u2019]", "'", re.sub(r"[\u201c\u201d]", '"', s))).strip().lower()


def cmd_validate(args) -> int:
    path = Path(args.ledger)
    if not path.is_file():
        print(f"error: no such file: {args.ledger}", file=sys.stderr)
        return 2
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            print(f"error: ledger missing columns: {', '.join(missing)}", file=sys.stderr)
            return 2
        rows = list(reader)
    src_dir = Path(args.source_dir) if args.source_dir else None
    errors, warns = [], []
    seen = set()
    counts: dict[str, int] = defaultdict(int)
    for r in rows:
        cid = r["claim_id"] or "(no id)"
        if cid in seen:
            errors.append(f"{cid}: duplicate claim_id")
        seen.add(cid)
        verdict = r["verdict"].strip().lower()
        scope = r["read_scope"].strip().lower()
        kinds = set(r["kind"].split("|"))
        counts[verdict or "unreviewed"] += 1
        if verdict and verdict not in VERDICTS:
            errors.append(f"{cid}: unknown verdict {verdict!r} (allowed: {', '.join(sorted(VERDICTS))})")
            continue
        if scope and scope not in READ_SCOPES:
            errors.append(f"{cid}: unknown read_scope {scope!r} (allowed: {', '.join(sorted(READ_SCOPES))})")
        if not verdict:
            if args.require_complete and r["high_impact"] == "Y":
                errors.append(f"{cid}: high-impact claim has no verdict")
            continue
        quote, pointer = r["evidence_quote"].strip(), r["evidence_pointer"].strip()
        notes = r["notes"].strip()
        if verdict in ("supported", "partial"):
            if not pointer:
                errors.append(f"{cid}: {verdict} verdict without evidence_pointer")
            if len(quote) < 8:
                errors.append(f"{cid}: {verdict} verdict without an evidence_quote (need the supporting passage)")
            if scope in ("", "none"):
                errors.append(f"{cid}: {verdict} verdict needs read_scope (what was actually read)")
            if scope in ("abstract-only", "metadata-only"):
                msg = f"{cid}: supported from {scope}; the claim needs the full text"
                (errors if kinds & {"numeric", "causal"} else warns).append(msg)
            if not r["cite_keys"].strip() and scope != "own-results" and verdict == "supported":
                errors.append(f"{cid}: no cited source and read_scope is not own-results; "
                              "point to the log or table that backs the claim")
        if verdict in ("partial", "unsupported", "cannot-check") and not notes:
            errors.append(f"{cid}: {verdict} verdict needs notes (sub-claims, mismatch, or why it cannot be checked)")
        if quote and src_dir:
            sf = r["source_file"].strip()
            if not sf:
                warns.append(f"{cid}: quote cannot be machine-checked (no source_file)")
            else:
                sp = src_dir / sf
                if not sp.is_file():
                    errors.append(f"{cid}: source_file {sf!r} not found in source dir")
                elif norm(quote) not in norm(sp.read_text(encoding="utf-8", errors="replace")):
                    errors.append(f"{cid}: evidence_quote not found verbatim in {sf}")
    print(f"ledger: {len(rows)} rows | " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    for w in warns:
        print(f"  warning: {w}")
    for e in errors:
        print(f"  ERROR: {e}")
    if errors:
        print(f"validate: {len(errors)} error(s)")
        return 1
    print("validate: ok")
    return 0


# -------------------------------------------------------------------- numbers

def is_year_like(tok: str) -> bool:
    return tok.isdigit() and 1900 <= int(tok) <= 2100


def cmd_numbers(args) -> int:
    headline_nums: dict[str, list] = defaultdict(list)
    body_nums: set[str] = set()
    for f in args.files:
        path = Path(f)
        if not path.is_file():
            print(f"error: no such file: {f}", file=sys.stderr)
            return 2
        for section, para in paragraphs(path):
            is_head = any(h in section for h in HEADLINE)
            for no, text in para:
                text = PLACEHOLDER.sub(" ", text)
                for m in NUM_TOKEN.finditer(text):
                    tok = m.group(0)
                    bare = tok.rstrip("%")
                    if is_year_like(bare) or (bare.isdigit() and len(bare) < 2 and "%" not in tok):
                        continue
                    (headline_nums[bare].append((path.name, no, section)) if is_head else body_nums.add(bare))
    findings = {n: locs for n, locs in headline_nums.items() if n not in body_nums}
    for n, locs in sorted(findings.items(), key=lambda kv: kv[1][0][1]):
        where = "; ".join(f"{f}:{ln} ({sec or 'top'})" for f, ln, sec in locs[:3])
        print(f"  headline number {n} not found in any non-headline section: {where}")
    print(f"numbers: {len(findings)} headline number(s) with no match in the body "
          "(lexical candidates; check rounding and units by hand)")
    return 1 if findings else 0


# ---------------------------------------------------------------------- reuse

def word_stream(path: Path):
    words = []
    for no, raw in enumerate(read_text(path), 1):
        for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", clean_words_line(raw)):
            words.append((w.lower(), no))
    return words


def cmd_reuse(args) -> int:
    draft = Path(args.draft)
    if not draft.is_file():
        print(f"error: no such file: {args.draft}", file=sys.stderr)
        return 2
    n, minrun = args.n, args.min_run
    dwords = word_stream(draft)
    total = 0
    for other in args.against:
        op = Path(other)
        if not op.is_file():
            print(f"error: no such file: {other}", file=sys.stderr)
            return 2
        owords = word_stream(op)
        index: dict[tuple, list[int]] = defaultdict(list)
        for i in range(len(owords) - n + 1):
            index[tuple(w for w, _ in owords[i:i + n])].append(i)
        i, runs = 0, []
        while i <= len(dwords) - n:
            key = tuple(w for w, _ in dwords[i:i + n])
            best = None
            for j in index.get(key, []):
                k = n
                while i + k < len(dwords) and j + k < len(owords) and dwords[i + k][0] == owords[j + k][0]:
                    k += 1
                if best is None or k > best[1]:
                    best = (j, k)
            if best and best[1] >= minrun:
                runs.append((i, best[0], best[1]))
                i += best[1]
            else:
                i += 1
        for di, oj, k in runs:
            snippet = " ".join(w for w, _ in dwords[di:di + min(k, 18)])
            print(f"  {k} shared words: {draft.name}:{dwords[di][1]} <-> {op.name}:{owords[oj][1]}  \"{snippet}...\"")
        total += len(runs)
    print(f"reuse: {total} shared run(s) of >= {minrun} words. Quotations and standard "
          "procedure text can be legitimate: review each run.")
    return 1 if total else 0


# ----------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract", help="candidate claim sentences to a ledger CSV")
    e.add_argument("files", nargs="+")
    e.add_argument("--out", help="write CSV here instead of stdout")
    e.set_defaults(fn=cmd_extract)
    v = sub.add_parser("validate", help="check a filled ledger")
    v.add_argument("ledger")
    v.add_argument("--source-dir", help="directory of source texts; verify quotes appear verbatim")
    v.add_argument("--require-complete", action="store_true", help="every high-impact row needs a verdict")
    v.set_defaults(fn=cmd_validate)
    nb = sub.add_parser("numbers", help="headline numbers with no counterpart in the body")
    nb.add_argument("files", nargs="+")
    nb.set_defaults(fn=cmd_numbers)
    r = sub.add_parser("reuse", help="shared word runs between a draft and supplied texts")
    r.add_argument("draft")
    r.add_argument("--against", nargs="+", required=True)
    r.add_argument("--n", type=int, default=8, help="shingle size in words (default 8)")
    r.add_argument("--min-run", type=int, default=12, help="report runs of at least this many words")
    r.set_defaults(fn=cmd_reuse)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
