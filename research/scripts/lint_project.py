#!/usr/bin/env python3
"""Project-level lint for the unified skill set (on top of lint_skills.py).

Checks, per skill:
  - PROVENANCE.md exists
  - agents/openai.yaml and INDEX.md are present and current (build_meta.py --check)
  - every sibling pointer in SKILL.md (error) and references/*.md (warning) names a real
    skill. English
    forms ("use `x`", "route to `x`") and Chinese forms ("用 `x`", "转 `x`", "见 `x`") are
    both recognised; valid names are the skills here plus those in external_skills.txt
  - scripts/*.py compile and contain no machine-specific absolute paths
  - no reference or SKILL file contains a machine-specific absolute path
  - section completeness (Overview / When to use / When NOT to use / Boundaries, with
    Chinese and custom-heading synonyms): reported as warnings; with --strict-sections
    each missing section is a violation

Exit 0 on clean, 1 on any violation.
"""

from __future__ import annotations

import argparse
import py_compile
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

SIBLING = re.compile(
    r"(?:\b[Uu]se|\b[Rr]oute(?:s|d)? to|\b[Hh]and(?:s)?(?: off)? to|\b[Pp]air(?:s)? with"
    r"|\b[Ff]eeds?|\b[Ff]rom|\b[Aa]fter|\b[Bb]efore"
    r"|用|改用|转|转给|交给|交由|见|参见|配合|调用|路由到|回到)\s*`([a-z0-9]+(?:-[a-z0-9]+)+)`"
)
# Backticked kebab-case tokens that follow a pointer verb but are tools, not skills.
NOT_SKILLS = {
    "python-docx", "python-pptx", "nvidia-smi", "allowed-tools", "fc-list",
    # module, attribute and style names that follow a pointer verb
    "claim-forward", "spec-check", "marker-end", "reference-led",
}
ABS_PATH = re.compile(r"(?:[A-Za-z]:[\/](?:Users|yx-learn|Program)|/Users/\w+|/home/\w+|~/\.(?:codex|agents|claude)/skills/\w)")

# section name -> (regex over heading lines, regex over the whole body as a fallback)
SECTIONS = {
    "overview": (r"Overview|概述|概览|简介|Capability Summary|总览", None),
    "when-to-use": (r"When to use|何时使用|适用|Triggering|触发|使用场景", None),
    "when-not-to-use": (r"When NOT|何时不用|不适用|不用|Do Not Use|分工", r"不适用[：:]|When NOT to use|Not for |分工"),
    "boundaries": (r"Boundaries|边界|Safety Boundaries|诚信|安全默认|Limits|限制", None),
}


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    end = text.find("\n---\n", 4)
    return yaml.safe_load(text[4:end])


def missing_sections(body: str) -> list[str]:
    headings = re.findall(r"^#{1,4}\s+(.*)$", body, re.M)
    out = []
    for key, (head_re, body_re) in SECTIONS.items():
        if any(re.search(head_re, h, re.I) for h in headings):
            continue
        if body_re and re.search(body_re, body):
            continue
        out.append(key)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict-sections", action="store_true", help="treat missing sections as violations")
    args = ap.parse_args()

    errors: list[str] = []
    warnings: list[str] = []
    names = {p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file()}
    ext = ROOT / "external_skills.txt"
    external = {l.strip() for l in ext.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")} if ext.exists() else set()

    for d in sorted(SKILLS.iterdir()):
        if not (d / "SKILL.md").is_file():
            continue
        frontmatter(d / "SKILL.md")  # must parse

        if not (d / "PROVENANCE.md").is_file():
            errors.append(f"{d.name}: missing PROVENANCE.md")

        body = (d / "SKILL.md").read_text(encoding="utf-8")
        miss = missing_sections(body)
        if miss:
            (errors if args.strict_sections else warnings).append(f"{d.name}/SKILL.md: missing section(s) {', '.join(miss)}")

        docs = [d / "SKILL.md"]
        if (d / "references").is_dir():
            docs += sorted((d / "references").rglob("*.md"))
        for md in docs:
            text = md.read_text(encoding="utf-8")
            for m in SIBLING.finditer(text):
                target = m.group(1)
                if target in names or target in external or target in NOT_SKILLS:
                    continue
                if target.startswith(("references-", "scripts-", "no-")) or "." in target:
                    continue
                msg = f"{md.relative_to(ROOT)}: pointer to unknown skill `{target}`"
                # SKILL.md is where routing happens, so it is a hard error; references
                # use backticks for labels and run names too, so they only warn.
                (errors if md.name == "SKILL.md" else warnings).append(msg)
            hit = ABS_PATH.search(text)
            if hit:
                errors.append(f"{md.relative_to(ROOT)}: machine-specific path {hit.group()!r}")

        scripts = d / "scripts"
        if scripts.is_dir():
            for py in sorted(scripts.rglob("*.py")):
                with tempfile.TemporaryDirectory() as tmp:
                    try:
                        py_compile.compile(str(py), cfile=str(Path(tmp) / "x.pyc"), doraise=True)
                    except py_compile.PyCompileError as exc:
                        errors.append(f"{py.relative_to(ROOT)}: does not compile: {exc.msg.strip()}")
                hit = ABS_PATH.search(py.read_text(encoding="utf-8"))
                if hit:
                    errors.append(f"{py.relative_to(ROOT)}: machine-specific path {hit.group()!r}")

    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_meta.py"), "--check"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode != 0:
        errors.extend(line.strip() for line in result.stdout.splitlines() if line.strip())

    for w in warnings:
        print(f"  warn: {w}")
    if errors:
        print(f"project-lint: {len(errors)} violation(s)")
        for e in errors:
            print(f"  {e}")
        return 1
    print(f"project-lint: {len(names)} skill(s) clean, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
