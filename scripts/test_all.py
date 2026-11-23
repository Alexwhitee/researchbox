#!/usr/bin/env python3
"""Run each skill's test suite in its own process and working directory."""

from __future__ import annotations

import subprocess
import sys

from lint_all import REPO, projects


def main() -> int:
    skills = [
        skill.parent for pack in projects()
        for skill in sorted((pack / "skills").glob("*/SKILL.md"))
    ]
    suites = []
    for root in [REPO / "scripts", REPO / "contracts", *skills]:
        modes = sorted(tests.parent for tests in (root / "references").glob("*/tests"))
        for directory in (root, root / "mcp-server", *modes):
            tests = directory / "tests"
            if any(tests.rglob("test_*.py")):
                if directory == root and root.name in {"research-explore", "safe-debug"}:
                    suites.extend((directory, [sys.executable, str(test.relative_to(directory))])
                                  for test in sorted(tests.glob("test_*.py")))
                else:
                    suites.append((directory, [sys.executable, "-m", "pytest", "-q", "tests"]))
            if any((tests / "unit").glob("*.test.mjs")):
                suites.append((directory, ["bun", "test", "tests/unit"]))
    failed = []
    for directory, command in suites:
        name = f"{directory.relative_to(REPO)} ({command[-1]})"
        print(f"\n=== {name} ===", flush=True)
        try:
            result = subprocess.run(command, cwd=directory, check=False)
            if result.returncode:
                failed.append(name)
        except FileNotFoundError as exc:
            print(exc, file=sys.stderr)
            failed.append(name)
    print(f"\n{len(suites) - len(failed)}/{len(suites)} suites passed")
    if failed:
        print("Failed: " + ", ".join(failed))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
