#!/usr/bin/env python3
# Adapted from academic-deai/scripts/content_lock.py and text_io.py
# MIT License, Copyright (c) 2026 Academic DeAI contributors.
# Local changes: English-only; single file, standard library only; adds cross-reference and
# label keys, named entities, hedge/booster strength, quantifiers and number words; masks
# citations, references and LaTeX layout arguments before counting prose categories.
"""content_lock.py: compare observable content between an original and a revised text.

Usage:
    python content_lock.py ORIGINAL REVISED [--terms-file TERMS.txt] [--format markdown|json] [--strict]

ORIGINAL and REVISED may be .txt, .md, .tex or .docx (or '-' for one of them from stdin).

The script counts, in each version, things that a language edit should not change silently:

  hard locks   numbers and p-values, citations, cross-reference and label keys, DOIs and URLs,
               code and math spans, and any exact terms listed in --terms-file
  soft signals named entities, hedges, boosters, negation, causal wording, quantifiers, number words

Status: FAIL when any hard lock differs, REVIEW when only soft signals differ, PASS otherwise.
A difference is a place to read, never proof of a meaning change. A PASS does not prove the
meaning is unchanged: it cannot see subject/object swaps ("A reduced B" vs "B reduced A"),
pronoun changes, or reordered conditions.

Exit status: 0 normally; 1 with --strict when status is FAIL; 2 on input errors.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

VERSION = "1.0.0"

# ---------------------------------------------------------------- reading

def read_text(path_arg: str) -> tuple[str, str]:
    """Return (text, kind) for stdin, .txt, .md, .tex or .docx."""
    if path_arg == "-":
        return sys.stdin.read(), "text"
    path = Path(path_arg).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"input file not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return _read_docx(path), "docx"
    if suffix == ".pdf":
        raise ValueError("PDF input is not supported; export an editable text, LaTeX or DOCX source")
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    return text, "latex" if suffix == ".tex" else "markdown" if suffix in {".md", ".markdown"} else "text"


def _read_docx(path: Path) -> str:
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    try:
        with zipfile.ZipFile(path) as archive:
            root = ET.fromstring(archive.read("word/document.xml"))
    except (OSError, zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        raise ValueError(f"could not read DOCX content: {path}") from exc
    paragraphs = []
    for para in root.findall(".//w:p", ns):
        parts = []
        for node in para.iter():
            name = node.tag.rsplit("}", 1)[-1]
            if name == "t" and node.text:
                parts.append(node.text)
            elif name in {"tab", "br", "cr"}:
                parts.append(" ")
        line = "".join(parts).strip()
        if line:
            paragraphs.append(line)
    return "\n\n".join(paragraphs)


def normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


# ---------------------------------------------------------------- patterns

_SIGN = r"[+\-\u2212]?"
_INTEGER = r"(?:\d{1,3}(?:,\d{3})+|\d+)"
_DECIMAL = rf"(?:{_INTEGER}(?:\.\d+)?|\.\d+)"
_NUMBER = rf"{_SIGN}{_DECIMAL}(?:[eE]{_SIGN}\d+)?"
_UNITS = ("mmol/L mol/L mg/dL ng/mL kg/m2 kHz MHz GHz mmHg bpm mL ms min Hz kPa Pa kg mg ng mm cm km "
          "mol mmol GB MB KB TB fps FPS GPUs GPU epochs epoch steps").split()
_UNIT_RE = "|".join(re.escape(u) for u in sorted(_UNITS, key=len, reverse=True))
_P_VALUE = rf"[pP]\s*(?:=|<|>|\u2264|\u2265)\s*{_NUMBER}"
NUMBER_RE = re.compile(
    rf"(?<![\w.])(?:{_P_VALUE}|{_NUMBER}(?:\s*(?:%|\u00b0C|\u00d7|x(?!\w)|{_UNIT_RE})(?!\w))?)(?!\w)"
)

_PARTICLE = r"(?:(?i:van|von|de|del|della|der|den|la|le|du)\s+){1,3}"
_SURNAME = r"[A-Z][A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u00ff'\u2019\-]+"
_AUTHOR = rf"(?:{_PARTICLE})?{_SURNAME}"
_AUTHOR_GROUP = rf"{_AUTHOR}(?:\s+(?:et\s+al\.|&\s+{_AUTHOR}|and\s+{_AUTHOR}))?"
_YEAR = r"(?:19|20)\d{2}[a-z]?"
NARRATIVE_CITE_RE = re.compile(rf"(?<!\w){_AUTHOR_GROUP}\s*\({_YEAR}\)")
PAREN_CITE_RE = re.compile(rf"\({_AUTHOR_GROUP},?\s*{_YEAR}(?:\s*;\s*{_AUTHOR_GROUP},?\s*{_YEAR})*\)")
NUMERIC_CITE_RE = re.compile(r"\[\s*\d+(?:\s*[-\u2013]\s*\d+)?(?:\s*[,;]\s*\d+(?:\s*[-\u2013]\s*\d+)?)*\s*\]")
LATEX_CITE_RE = re.compile(
    r"\\(?:cite[A-Za-z]*|(?:paren|text|auto|foot|smart|super|full|no)cites?)\*?(?:\s*\[[^\]]*\]){0,2}\s*\{(?P<keys>[^{}]+)\}"
)
LATEX_REF_RE = re.compile(
    r"\\(?P<cmd>ref|eqref|cref|Cref|autoref|pageref|vref|nameref|label)\*?\s*\{(?P<keys>[^{}]+)\}"
)
TEXT_REF_RE = re.compile(
    r"\b(?P<kind>Fig(?:ure)?s?|Tab(?:le)?s?|Sec(?:tion)?s?|Eq(?:uation)?s?|Appendix|Algorithm|Alg|Theorem|Lemma|Proposition|Corollary)\b\.?\s*"
    r"\(?(?P<num>[A-Z]?\d+(?:\.\d+)*[a-z]?)\)?"
)
_REF_KIND = {"fig": "figure", "tab": "table", "sec": "section", "eq": "equation", "alg": "algorithm",
             "app": "appendix", "the": "theorem", "lem": "lemma", "pro": "proposition", "cor": "corollary"}
DOI_RE = re.compile(r"(?<!\w)10\.\d{4,9}/[^\s<>\"']+", re.I)
URL_RE = re.compile(r"https?://[^\s<>\"']+", re.I)

_FENCE_RE = re.compile(r"^ {0,3}(?P<f>`{3,}|~{3,})[^\n]*\n.*?^ {0,3}(?P=f)[ \t]*$", re.M | re.S)
_INLINE_CODE_RE = re.compile(r"(?<!`)(?P<t>`+)(?!`)[^\n]*?(?<!`)(?P=t)(?!`)")
_MATH_ENVS = ("displaymath equation align alignat flalign gather multline split math eqnarray").split()
_MATH_ENV_RE = re.compile(
    r"\\begin\{(?P<e>" + "|".join(re.escape(e) + r"\*?" for e in _MATH_ENVS) + r")\}.*?\\end\{(?P=e)\}", re.S
)
_MATH_RES = [
    _MATH_ENV_RE,
    re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$", re.S),
    re.compile(r"(?<!\\)\\\[.*?(?<!\\)\\\]", re.S),
    re.compile(r"(?<!\\)\\\(.*?(?<!\\)\\\)", re.S),
    re.compile(r"(?<![\\$])\$(?!\$)[^\n$]*?(?<!\\)\$(?!\$)"),
]

# LaTeX layout arguments that carry numbers but no content.
_LAYOUT_RE = re.compile(
    r"\\(?:includegraphics|vspace|hspace|setlength|addtolength|usepackage|documentclass|input|include|"
    r"bibliography|bibliographystyle|geometry|renewcommand|newcommand|def)\*?(?:\s*\[[^\]]*\])*(?:\s*\{[^{}]*\})*"
)
_BEGIN_END_RE = re.compile(r"\\(?:begin|end)\{[^{}]*\}(?:\[[^\]]*\])?")
_COMMAND_RE = re.compile(r"\\[A-Za-z]+\*?(?:\s*\[[^\]]*\])*")

# Soft signals. Matching is case-insensitive on whole words; stems cover inflections.
HEDGES = (
    r"may|might|could|possibly|perhaps|probably|likely|unlikely|potentially|presumably|arguably|"
    r"suggest(?:s|ed|ing)?|appear(?:s|ed|ing)?|seem(?:s|ed|ing)?|tend(?:s|ed|ing)?|indicat(?:e|es|ed|ing)|"
    r"roughly|approximately|somewhat|partly|partially|in part|to some extent|consistent with|"
    r"preliminary|tentative(?:ly)?|hypothes[ie]s(?:e|ed|ize|ized)?"
)
BOOSTERS = (
    r"prov(?:e|es|ed|en|ing)|demonstrat(?:e|es|ed|ing)|establish(?:es|ed|ing)?|confirm(?:s|ed|ing)?|"
    r"show(?:s|ed|n|ing)?|clearly|obviously|definitely|certainly|undoubtedly|conclusive(?:ly)?|"
    r"always|must|necessarily|guarantee(?:s|d)?|ensure(?:s|d)?|inevitabl[ey]|"
    r"unprecedented|state-of-the-art|superior|best|first"
)
NEGATION = r"neither|without|never|none|nor|not|no|cannot|[A-Za-z]+n['\u2019]t"
CAUSAL = (
    r"result(?:s|ed|ing)? in|lead(?:s|ing)? to|led to|caus(?:e|es|ed|ing)|due to|because|"
    r"driv(?:e|es|en|ing)|drove|produc(?:e|es|ed|ing)|prevent(?:s|ed|ing)?|therefore|thus|hence|consequently"
)
QUANTIFIERS = (
    r"all|every|each|any|both|most|many|much|some|few|several|only|always|never|often|usually|"
    r"sometimes|rarely|seldom|entirely|fully|majority|minority|none|nearly|almost|"
    r"one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million|billion|half|twice|double|triple"
)
ACRONYM_RE = re.compile(
    r"\b(?:[A-Z]{2,}[A-Za-z0-9]*(?:-[A-Za-z0-9]+)*|[A-Z][a-z]+[A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*|[A-Za-z]+-\d+[A-Za-z0-9]*)\b"
)
MIDSENTENCE_CAP_RE = re.compile(r"(?<=[a-z,;]\s)[A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,})*")


def _word_re(alternation: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![\w-])(?:{alternation})(?![\w-])", re.I)


HEDGE_RE, BOOSTER_RE = _word_re(HEDGES), _word_re(BOOSTERS)
NEGATION_RE, CAUSAL_RE, QUANT_RE = _word_re(NEGATION), _word_re(CAUSAL), _word_re(QUANTIFIERS)

# ---------------------------------------------------------------- extraction

def _spans(text: str, patterns) -> list[tuple[int, int]]:
    found = []
    for pat in patterns:
        found.extend(m.span() for m in pat.finditer(text))
    return found


def _non_overlapping(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    kept: list[tuple[int, int]] = []
    for start, end in sorted(set(spans), key=lambda s: (s[0], -s[1])):
        if not kept or start >= kept[-1][1]:
            kept.append((start, end))
    return kept


def _mask(text: str, spans: list[tuple[int, int]]) -> str:
    chars = list(text)
    for start, end in spans:
        for i in range(start, end):
            if chars[i] != "\n":
                chars[i] = " "
    return "".join(chars)


def strip_tex_comments(text: str) -> str:
    out = []
    for line in text.split("\n"):
        i = 0
        while i < len(line):
            if line[i] == "\\":
                i += 2
                continue
            if line[i] == "%":
                line = line[:i]
                break
            i += 1
        out.append(line)
    return "\n".join(out)


def _split_keys(raw: str) -> list[str]:
    return [k.strip() for k in raw.split(",") if k.strip()]


def _trim(value: str) -> str:
    value = value.rstrip(".,;:!?")
    while value.endswith(")") and value.count(")") > value.count("("):
        value = value[:-1]
    return value


def build_snapshot(raw: str, kind: str, terms: list[str]) -> dict[str, Counter]:
    text = normalize(raw)
    if kind == "latex":
        text = strip_tex_comments(text)

    protected_spans = _non_overlapping(_spans(text, [_FENCE_RE, _INLINE_CODE_RE, *_MATH_RES]))
    protected = Counter(text[s:e] for s, e in protected_spans)
    work = _mask(text, protected_spans)

    citations: Counter = Counter()
    refs: Counter = Counter()
    mask_spans: list[tuple[int, int]] = []

    for m in LATEX_CITE_RE.finditer(work):
        citations.update(_split_keys(m.group("keys")))
        mask_spans.append(m.span())
    for m in LATEX_REF_RE.finditer(work):
        cmd = "label" if m.group("cmd") == "label" else "ref"
        refs.update(f"{cmd}:{k}" for k in _split_keys(m.group("keys")))
        mask_spans.append(m.span())
    for pat in (NARRATIVE_CITE_RE, PAREN_CITE_RE, NUMERIC_CITE_RE):
        for m in pat.finditer(work):
            if not any(m.start() < e and s < m.end() for s, e in mask_spans):
                value = m.group(0)
                citations[re.sub(r"\s+", "", value) if value.startswith("[") else re.sub(r"\s+", " ", value)] += 1
                mask_spans.append(m.span())
    for m in TEXT_REF_RE.finditer(work):
        word = m.group("kind").lower()
        kind_word = next((v for k, v in _REF_KIND.items() if word.startswith(k)), word)
        refs[f"{kind_word} {m.group('num')}"] += 1
        mask_spans.append(m.span())

    identifiers: Counter = Counter()
    for pat in (DOI_RE, URL_RE):
        for m in pat.finditer(work):
            identifiers[_trim(m.group(0))] += 1
            mask_spans.append(m.span())

    work = _mask(work, _non_overlapping(mask_spans))
    if kind == "latex":
        work = _mask(work, [m.span() for m in _LAYOUT_RE.finditer(work)])
        work = work.replace("\\%", "%")
        work = _BEGIN_END_RE.sub(" ", work)
        work = _COMMAND_RE.sub(" ", work)
        work = work.replace("{", " ").replace("}", " ")

    numbers = Counter(m.group(0) for m in NUMBER_RE.finditer(work))

    entities: Counter = Counter()
    for m in ACRONYM_RE.finditer(work):
        entities[m.group(0)] += 1
    for m in MIDSENTENCE_CAP_RE.finditer(work):
        if not ACRONYM_RE.fullmatch(m.group(0)):
            entities[m.group(0)] += 1

    def count(pattern: re.Pattern[str]) -> Counter:
        return Counter(re.sub(r"\s+", " ", m.group(0).lower()) for m in pattern.finditer(work))

    norm_terms = [normalize(t.strip()) for t in terms if t.strip()]
    term_counts = Counter({t: text.count(t) for t in dict.fromkeys(norm_terms) if text.count(t)})

    return {
        "numbers": numbers,
        "citations": citations,
        "references": refs,
        "identifiers": identifiers,
        "protected_spans": protected,
        "terms": term_counts,
        "entities": entities,
        "hedges": count(HEDGE_RE),
        "boosters": count(BOOSTER_RE),
        "negation": count(NEGATION_RE),
        "causal": count(CAUSAL_RE),
        "quantifiers": count(QUANT_RE),
    }


HARD = ("numbers", "citations", "references", "identifiers", "protected_spans", "terms")
SOFT = ("entities", "hedges", "boosters", "negation", "causal", "quantifiers")
LABELS = {
    "numbers": "Numbers, units and p-values",
    "citations": "Citations (author-year, numeric, LaTeX keys)",
    "references": "Cross-references and labels",
    "identifiers": "DOIs and URLs",
    "protected_spans": "Code and math spans",
    "terms": "Protected terms (from --terms-file)",
    "entities": "Named entities (approximate)",
    "hedges": "Hedges (weaker claim strength)",
    "boosters": "Boosters (stronger claim strength)",
    "negation": "Negation",
    "causal": "Causal wording",
    "quantifiers": "Quantifiers and number words",
}


def build_report(before: dict[str, Counter], after: dict[str, Counter], meta: dict) -> dict:
    categories = {}
    changed = set()
    for name in HARD + SOFT:
        b, a = before[name], after[name]
        removed, added = sorted((b - a).elements()), sorted((a - b).elements())
        categories[name] = {
            "kind": "hard" if name in HARD else "soft",
            "before_count": sum(b.values()),
            "after_count": sum(a.values()),
            "removed": removed,
            "added": added,
        }
        if removed or added:
            changed.add(name)
    status = "FAIL" if changed & set(HARD) else "REVIEW" if changed else "PASS"
    return {"tool": {"name": "content_lock", "version": VERSION, "semantic_equivalence": False},
            "sources": meta, "status": status, "categories": categories}


def _cell(values: list[str], limit: int = 12) -> str:
    if not values:
        return ""
    shown = [v.replace("|", "\\|").replace("\n", " ") for v in values[:limit]]
    extra = f" (+{len(values) - limit} more)" if len(values) > limit else ""
    return "; ".join(f"`{v[:70]}`" for v in shown) + extra


def render_markdown(report: dict) -> str:
    lines = [
        "# Content-lock report", "",
        f"**Status: {report['status']}**", "",
        f"- original: `{report['sources']['before']}`",
        f"- revised: `{report['sources']['after']}`", "",
    ]
    for group, title in (("hard", "Hard locks (a difference needs an explanation or a revert)"),
                         ("soft", "Soft signals (a difference needs a read in context)")):
        lines += [f"## {title}", "", "| Category | Before | After | Removed | Added |", "|---|---:|---:|---|---|"]
        for name, data in report["categories"].items():
            if data["kind"] != group:
                continue
            lines.append(f"| {LABELS[name]} | {data['before_count']} | {data['after_count']} | "
                         f"{_cell(data['removed'])} | {_cell(data['added'])} |")
        lines.append("")
    lines += [
        "## How to read this", "",
        "- FAIL: a hard lock differs. Either the edit was meant to change it (then tell the author and get a confirmation) or it was a slip (revert it).",
        "- REVIEW: only soft signals differ. A changed inflection (suggests / suggest) is usually noise. Read each other changed sentence: a lost hedge, a new booster, a dropped negation or a new causal verb can change what the paper claims.",
        "- PASS: nothing the script can see changed. This does not prove the meaning is unchanged; it cannot see swapped subjects and objects, moved conditions, or changed pronoun targets.",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("revised")
    ap.add_argument("--terms-file", help="UTF-8 file, one exact protected term per line")
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown")
    ap.add_argument("--strict", action="store_true", help="exit 1 when status is FAIL")
    ap.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    args = ap.parse_args(argv)
    try:
        before_text, before_kind = read_text(args.original)
        after_text, after_kind = read_text(args.revised)
        if not before_text.strip() or not after_text.strip():
            raise ValueError("one of the inputs has no analyzable text")
        terms = []
        if args.terms_file:
            terms = Path(args.terms_file).read_text(encoding="utf-8-sig").splitlines()
        report = build_report(
            build_snapshot(before_text, before_kind, terms),
            build_snapshot(after_text, after_kind if after_kind != "text" else before_kind, terms),
            {"before": args.original, "after": args.revised},
        )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.format == "json" else render_markdown(report))
    return 1 if args.strict and report["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
