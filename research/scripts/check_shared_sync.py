#!/usr/bin/env python3
"""Shared-reference sync checker for Supervisor-Skills.

Skills remain independently installable. Check registered Python copies byte for
byte, including their first lines. Markdown may have a leading HTML origin header.
Detect new runtime copies under shared directories even before registration.

Exit 0 when all pairs match, 1 on any divergence. Prints one line per
violation.
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path("skills")

# canonical (relative to SKILL_ROOT) -> list of copies (same)
SHARED: dict[str, list[str]] = {
    **{
        f"paper-reproduction/_bundled/shared/scripts/{name}.py": [
            f"experiment-run/scripts/shared/{name}.py",
            f"research-explore/scripts/shared/scripts/{name}.py",
        ]
        for name in ("runtime_runner", "model_adapter", "command_utils", "resource_monitor", "write_run_bundle")
    },
    "paper-reproduction/_bundled/shared/scripts/write_explore_bundle.py": [
        "research-explore/scripts/shared/scripts/write_explore_bundle.py",
    ],
    "paper-reproduction/references/explore-variant-spec.md": [
        "research-explore/references/explore-variant-spec.md",
    ],
}


def strip_header(text: str) -> str:
    """Drop one leading HTML comment block (the canonical/copy header)."""
    stripped = text.lstrip()
    if stripped.startswith("<!--"):
        end = stripped.find("-->")
        if end != -1:
            return stripped[end + 3 :].lstrip("\n")
    return text


def comparable(path):
    if path.suffix == ".py":
        return path.read_bytes()
    return strip_header(path.read_text(encoding="utf-8"))


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    errors: list[str] = []

    root = repo_root / SKILL_ROOT
    registered = {path for canonical, copies in SHARED.items() for path in (canonical, *copies)}
    runtime = {Path(name).name for name in SHARED if name.endswith(".py")}
    for path in root.glob("*/**/shared/**/*.py"):
        rel = path.relative_to(root).as_posix()
        if path.name in runtime and rel not in registered:
            errors.append(f"unregistered shared copy: {rel}")

    for canonical_rel, copies in SHARED.items():
        canonical = repo_root / SKILL_ROOT / canonical_rel
        if not canonical.is_file():
            errors.append(f"canonical missing: {canonical_rel}")
            continue
        canonical_body = comparable(canonical)
        for copy_rel in copies:
            copy = repo_root / SKILL_ROOT / copy_rel
            if not copy.is_file():
                errors.append(f"copy missing: {copy_rel}")
                continue
            if comparable(copy) != canonical_body:
                errors.append(
                    f"out of sync: {copy_rel} differs from canonical {canonical_rel}"
                )

    if errors:
        print(f"shared-sync: {len(errors)} violation(s)")
        for e in errors:
            print(f"  {e}")
        return 1

    n_pairs = sum(len(v) for v in SHARED.values())
    print(f"shared-sync: {n_pairs} copy(ies) in sync")
    return 0


if __name__ == "__main__":
    sys.exit(main())
