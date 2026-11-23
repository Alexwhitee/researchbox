#!/usr/bin/env python3
"""Check a submission statement for leftover placeholders and missing required parts.

Usage:
    python check_statement.py --kind {disclosure,credit,funding,availability,cover-letter,generic}
                              [--strict] FILE

HTML comments (the instruction block at the top of each template) are ignored.
Exit codes: 0 no errors (warnings are printed), 1 at least one error
(or any warning with --strict), 2 usage or file problem.

The script cannot know whether a statement is true. It only finds unfilled slots,
unknown CRediT roles, and statements that omit parts the template requires.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CREDIT_ROLES = [
    "Conceptualization", "Data curation", "Formal analysis", "Funding acquisition",
    "Investigation", "Methodology", "Project administration", "Resources", "Software",
    "Supervision", "Validation", "Visualization",
    "Writing - original draft", "Writing - review & editing",
]
ROLE_KEYS = {r.lower(): r for r in CREDIT_ROLES}

PLACEHOLDER_WORDS = re.compile(r"\b(TBD|TODO|FIXME|XXX|lorem ipsum|your name|insert here)\b", re.I)
SLOT_BRACES = re.compile(r"[{}]")
SLOT_BRACKETS = re.compile(r"\[[^\]\n]*\](?!\()")
SLOT_ANGLE = re.compile(r"<[A-Za-z][^>\n]{0,40}>")


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def norm_role(role: str) -> str:
    r = role.strip().rstrip(".").lower()
    r = r.replace("–", "-").replace("—", "-").replace("--", "-")
    r = re.sub(r"\s*-\s*", " - ", r)
    r = re.sub(r"\s+", " ", r)
    return r


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def check_placeholders(text: str, errors: list[str]) -> None:
    for pat, label in (
        (SLOT_BRACES, "unfilled {slot}"),
        (SLOT_BRACKETS, "bracketed placeholder"),
        (SLOT_ANGLE, "angle-bracket placeholder"),
        (PLACEHOLDER_WORDS, "placeholder word"),
    ):
        for m in pat.finditer(text):
            errors.append(f"line {line_of(text, m.start())}: {label}: {m.group()!r}")


def check_disclosure(text: str, errors: list[str], warnings: list[str]) -> None:
    low = text.lower()
    if not re.search(r"\bused\b|\bwas used\b|\bwere used\b|\bemployed\b", low):
        errors.append("states no use of a tool (expected 'used' or similar)")
    if "responsib" not in low:
        warnings.append("no responsibility sentence; add it only if the authors confirm it and the venue asks for it")
    if not re.search(r"review|verif|check|edit", low):
        warnings.append("no statement of human review or verification; add it only if the authors did it")
    if re.search(r"\b(author|co-author)s?\b[^.\n]{0,40}\b(chatgpt|gpt|claude|gemini|copilot|llm|ai)\b", low) and re.search(
        r"\bauthor list\b|\blisted as (an )?author\b", low
    ):
        errors.append("an AI tool appears to be listed as an author; venues state AI cannot be an author")


def check_credit(text: str, errors: list[str], warnings: list[str]) -> None:
    used: set[str] = set()
    authors = 0
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.lower().startswith("author contributions"):
            continue
        if ":" not in line:
            errors.append(f"line {i}: expected 'Name: Role, Role.' got {line!r}")
            continue
        name, roles = line.split(":", 1)
        authors += 1
        if not name.strip():
            errors.append(f"line {i}: empty author name")
        parts = [p for p in re.split(r"[,;]\s*", roles) if p.strip()]
        if not parts:
            errors.append(f"line {i}: author {name.strip()!r} has no roles")
        for p in parts:
            key = norm_role(p)
            if key in ROLE_KEYS:
                used.add(ROLE_KEYS[key])
            else:
                errors.append(f"line {i}: {p.strip()!r} is not one of the 14 CRediT roles")
    if authors == 0:
        errors.append("no author lines found")
    missing = [r for r in CREDIT_ROLES if r not in used]
    if missing and authors:
        warnings.append("roles not assigned to anyone (fine if none applies): " + ", ".join(missing))


def check_funding(text: str, errors: list[str], warnings: list[str]) -> None:
    low = text.lower()
    if "funding" not in low:
        errors.append("no 'Funding' statement")
    supported = re.search(r"supported by|funded by|received funding|grant", low)
    nofund = re.search(r"no specific grant|received no (specific )?funding|no funding", low)
    if not supported and not nofund:
        errors.append("funding statement names neither a funder nor 'no funding'")
    if supported and not nofund and not re.search(r"\d", text):
        warnings.append("funder named but no grant number found")
    if not re.search(r"interest|competing|conflict", low):
        warnings.append("no conflict-of-interest statement")


def check_availability(text: str, errors: list[str], warnings: list[str]) -> None:
    low = text.lower()
    if "availab" not in low:
        errors.append("no data or code availability statement")
    if re.search(r"will be (made )?(available|released|open[- ]sourced|public)", low):
        warnings.append("'will be released' is a promise, not availability; say so explicitly or give the link")
    if re.search(r"https?://", low) is None and re.search(r"doi|repository|github|zenodo|available (from|upon|on request)", low) is None:
        warnings.append("no repository, DOI, or access route named")


def check_cover(text: str, errors: list[str], warnings: list[str]) -> None:
    if not re.search(r"^\s*dear\b", text, re.I | re.M):
        errors.append("no salutation ('Dear ...')")
    if not re.search(r"[\"“][^\"”\n]{5,}[\"”]", text):
        errors.append("manuscript title not quoted")
    if not re.search(r"sincerely|yours|best regards|kind regards", text, re.I):
        errors.append("no sign-off")
    words = len(text.split())
    if words > 450:
        warnings.append(f"{words} words; a cover letter should fit one page")
    if not re.search(r"not (been )?(previously )?published|not under consideration", text, re.I):
        warnings.append("no originality confirmation; include only if the authors confirm it")


CHECKS = {
    "disclosure": check_disclosure,
    "credit": check_credit,
    "funding": check_funding,
    "availability": check_availability,
    "cover-letter": check_cover,
    "generic": lambda t, e, w: None,
}


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--kind", choices=sorted(CHECKS), default="generic")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = ap.parse_args()

    path = Path(args.file)
    try:
        text = strip_comments(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    if not text.strip():
        errors.append("statement is empty after removing comments")
    else:
        if args.kind != "credit":
            check_placeholders(text, errors)
        else:
            check_placeholders("\n".join(l for l in text.splitlines() if True), errors)
        CHECKS[args.kind](text, errors, warnings)

    for e in errors:
        print(f"ERROR   {e}")
    for w in warnings:
        print(f"WARNING {w}")
    if not errors and not warnings:
        print("OK")
    elif not errors:
        print("OK with warnings")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
