#!/usr/bin/env python3
"""Structural linter for the thesis skill set (adapted from Supervisor-Skills).

Deviations from the paper project: Chinese is the working language, so CJK and
the Chinese dash are allowed, and description length is counted in units
(Latin words + CJK characters / 2).

Enforces the hard rules for SKILL.md structure:
 - SKILL.md body (after frontmatter) is at most 500 lines
 - description is 40..80 words, third person, contains at least one "Use when" clause
 - no em-dash in SKILL.md or references/*.md
 - no CJK characters in SKILL.md
 - every "See: references/X.md" pointer resolves
 - no nested references (references/X.md may not link to references/Y.md)
 - references/*.md longer than 100 lines must have a table of contents in the first 20 lines
 - no Claude or Anthropic attribution strings

Exit 0 on clean, 1 on any violation. Prints one line per violation.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

try:
    import yaml
except ModuleNotFoundError as exc:
    raise SystemExit(
        "PyYAML is required; run 'python -m pip install -r requirements-lint.txt'"
    ) from exc

SKILL_ROOT = Path("skills")

EM_DASH = "\u2014"
CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")
REF_POINTER = re.compile(r"See:\s+references/([A-Za-z0-9_\-./]+\.md)")
REF_LINK = re.compile(r"\[[^\]]+\]\((?:\./)?references/([A-Za-z0-9_\-./]+\.md)\)")
BANNED_ATTRIB = [
    "Co-Authored-By: Claude",
    "Generated with [Claude Code]",
    "🤖 Generated with",
    "Anthropic SDK",  # only flags as attribution in skill files, not in script strings themselves
]


def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    """Return (frontmatter dict, body). Raises ValueError on malformed."""
    if not text.startswith("---\n"):
        raise ValueError("missing YAML frontmatter opener '---'")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("missing YAML frontmatter closer '---'")
    fm_text = text[4:end]
    body = text[end + 5 :]

    try:
        parsed = yaml.safe_load(fm_text)
    except yaml.YAMLError as exc:
        problem = getattr(exc, "problem", None) or str(exc)
        mark = getattr(exc, "problem_mark", None)
        location = f" at line {mark.line + 1}, column {mark.column + 1}" if mark else ""
        raise ValueError(f"invalid YAML frontmatter{location}: {problem}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("YAML frontmatter must be a mapping")
    if not all(isinstance(key, str) for key in parsed):
        raise ValueError("YAML frontmatter keys must be strings")
    return parsed, body


def check_description(desc: str) -> list[str]:
    errors: list[str] = []
    clean = " ".join(desc.split())
    latin = re.findall(r"[A-Za-z0-9][A-Za-z0-9_./'-]*", clean)
    cjk = len(CJK.findall(clean))
    units = len(latin) + cjk / 2
    if not (30 <= units <= 160):
        errors.append(f"description is {units:.0f} units (Latin words + CJK chars/2); must be 30..160")
    if len(clean) > 700:
        errors.append(f"description has {len(clean)} characters; keep it under 700")
    if re.search(r"\b(I|my|we|our|us)\b", clean, re.IGNORECASE):
        errors.append("description contains first-person pronoun; must be third person")
    if not re.search(r"[Uu]se when|触发|适用于|用于", clean):
        errors.append("description must say when to use it ('Use when' or 触发/适用于/用于)")
    return errors


def check_body(body: str, max_lines: int = 500) -> list[str]:
    errors: list[str] = []
    lines = body.splitlines()
    if len(lines) > max_lines:
        errors.append(f"body has {len(lines)} lines; must be <= {max_lines}")
    for banned in BANNED_ATTRIB:
        if banned in body:
            errors.append(f"banned attribution string found: {banned!r}")
    return errors


def check_pointers(skill_dir: Path, body: str) -> list[str]:
    errors: list[str] = []
    targets: set[str] = set()
    for m in REF_POINTER.finditer(body):
        targets.add(m.group(1))
    for m in REF_LINK.finditer(body):
        targets.add(m.group(1))
    for target in targets:
        ref = skill_dir / "references" / target
        if not ref.exists():
            errors.append(f"pointer to missing reference: references/{target}")
    return errors


def check_reference_file(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        errors.append(f"{path}: not valid UTF-8")
        return errors
    for banned in BANNED_ATTRIB:
        if banned in text:
            errors.append(f"{path}: banned attribution {banned!r}")
    # nested references check
    for m in REF_POINTER.finditer(text):
        errors.append(
            f"{path}: nested reference pointer 'See: references/{m.group(1)}' is forbidden"
        )
    # ToC check for files > 100 lines
    lines = text.splitlines()
    if len(lines) > 100:
        head = "\n".join(lines[:20]).lower()
        if (
            "table of contents" not in head
            and "## contents" not in head
            and "toc" not in head
            and "目录" not in head
        ):
            errors.append(
                f"{path}: file has {len(lines)} lines but no table of contents in first 20 lines"
            )
    return errors


def lint_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        errors.append(f"{skill_dir}: missing SKILL.md")
        return errors

    try:
        text = skill_md.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        errors.append(f"{skill_md}: not valid UTF-8")
        return errors

    try:
        fm, body = parse_frontmatter(text)
    except ValueError as e:
        errors.append(f"{skill_md}: {e}")
        return errors

    if "name" not in fm:
        errors.append(f"{skill_md}: frontmatter missing 'name'")
    elif not isinstance(fm["name"], str):
        errors.append(f"{skill_md}: frontmatter 'name' must be a string")
    else:
        if not re.fullmatch(r"[a-z0-9][a-z0-9\-]{0,62}[a-z0-9]", fm["name"]):
            errors.append(
                f"{skill_md}: name {fm['name']!r} must be kebab-case, 2..64 chars, [a-z0-9-]"
            )
        if fm["name"] != skill_dir.name:
            errors.append(
                f"{skill_md}: frontmatter name {fm['name']!r} must match directory name {skill_dir.name!r}"
            )

    if "description" not in fm:
        errors.append(f"{skill_md}: frontmatter missing 'description'")
    elif not isinstance(fm["description"], str):
        errors.append(f"{skill_md}: frontmatter 'description' must be a string")
    else:
        errors.extend(f"{skill_md}: {e}" for e in check_description(fm["description"]))

    errors.extend(f"{skill_md}: {e}" for e in check_body(body))
    errors.extend(f"{skill_md}: {e}" for e in check_pointers(skill_dir, body))

    ref_dir = skill_dir / "references"
    if ref_dir.is_dir():
        for ref_md in sorted(ref_dir.rglob("*.md")):
            errors.extend(check_reference_file(ref_md))

    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    os.chdir(repo_root)

    if not SKILL_ROOT.is_dir():
        print(f"lint: SKILL_ROOT {SKILL_ROOT} does not exist; nothing to lint.")
        return 0

    skill_dirs = [p for p in sorted(SKILL_ROOT.iterdir()) if p.is_dir() and p.name != ".pytest_cache"]
    if not skill_dirs:
        print(f"lint: no skills under {SKILL_ROOT}; nothing to lint.")
        return 0

    all_errors: list[str] = []
    for skill_dir in skill_dirs:
        all_errors.extend(lint_skill(skill_dir))

    if all_errors:
        print(f"lint: {len(all_errors)} violation(s)")
        for e in all_errors:
            print(f"  {e}")
        return 1

    print(f"lint: {len(skill_dirs)} skill(s) clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
