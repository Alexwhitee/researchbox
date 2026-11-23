#!/usr/bin/env python3
"""Shared-reference sync checker for Supervisor-Skills.

Some reference files are shared across skills. Because every skill
directory must stay self-contained (a user may copy a single skill
folder), shared files are duplicated per consuming skill: one copy is
canonical, the others carry a header comment pointing at it.

This script verifies that every copy is byte-identical to its canonical
after stripping the leading HTML comment header from both sides, so the
headers may differ ("Canonical copy..." versus "Copy...") while the
content may not.

Exit 0 when all pairs match, 1 on any divergence. Prints one line per
violation.
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path("skills")

# canonical (relative to SKILL_ROOT) -> list of copies (same)
SHARED: dict[str, list[str]] = {
    # experiment-run (training mode) keeps its own copy of the runtime helpers so the skill folder works alone.
    "paper-reproduction/_bundled/shared/scripts/runtime_runner.py": [
        "experiment-run/scripts/shared/runtime_runner.py",
    ],
    "paper-reproduction/_bundled/shared/scripts/model_adapter.py": [
        "experiment-run/scripts/shared/model_adapter.py",
    ],
    "paper-reproduction/_bundled/shared/scripts/command_utils.py": [
        "experiment-run/scripts/shared/command_utils.py",
    ],
    "paper-reproduction/_bundled/shared/scripts/resource_monitor.py": [
        "experiment-run/scripts/shared/resource_monitor.py",
    ],
    "paper-reproduction/_bundled/shared/scripts/write_run_bundle.py": [
        "experiment-run/scripts/shared/write_run_bundle.py",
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


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    errors: list[str] = []

    for canonical_rel, copies in SHARED.items():
        canonical = repo_root / SKILL_ROOT / canonical_rel
        if not canonical.exists():
            errors.append(f"canonical missing: {canonical_rel}")
            continue
        canonical_body = strip_header(canonical.read_text(encoding="utf-8"))
        for copy_rel in copies:
            copy = repo_root / SKILL_ROOT / copy_rel
            if not copy.exists():
                errors.append(f"copy missing: {copy_rel}")
                continue
            if strip_header(copy.read_text(encoding="utf-8")) != canonical_body:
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
