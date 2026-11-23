#!/usr/bin/env python3
"""Run every skill pack's checks plus cross-pack consistency checks.

Per pack (auto-discovered: every top-level directory that has a skills/ folder):
  scripts/lint_skills.py, scripts/lint_project.py (which also runs build_meta.py --check),
  scripts/check_shared_sync.py

Cross-chain contracts (contracts/):
  - unit tests for ledger_map.py

Across packs:
  - skill names are unique over all packs
  - every name in a pack's external_skills.txt is a real skill in some other pack
    (and not one of its own)

Exit 0 when everything passes, 1 otherwise. Pass --strict-sections to make missing
SKILL.md sections a violation instead of a warning.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def projects() -> list[Path]:
    return sorted(p for p in REPO.iterdir() if p.is_dir() and (p / "skills").is_dir())


def skill_names(project: Path) -> set[str]:
    return {d.name for d in (project / "skills").iterdir() if (d / "SKILL.md").is_file()}


def external(project: Path) -> list[str]:
    f = project / "external_skills.txt"
    if not f.exists():
        return []
    return [l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def run(project: Path, script: str, extra: list[str]) -> tuple[bool, str]:
    path = project / "scripts" / script
    if not path.is_file():
        return True, f"(no {script}, skipped)"
    proc = subprocess.run(
        [sys.executable, str(path), *extra], cwd=project,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    out = (proc.stdout + proc.stderr).strip()
    return proc.returncode == 0, out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict-sections", action="store_true")
    args = ap.parse_args()

    failures: list[str] = []
    projs = projects()
    if not projs:
        print("no skill packs (top-level directories with a skills/ folder) found")
        return 1

    for p in projs:
        for script in ("lint_skills.py", "lint_project.py", "check_shared_sync.py"):
            extra = ["--strict-sections"] if (script == "lint_project.py" and args.strict_sections) else []
            ok, out = run(p, script, extra)
            last = out.splitlines()[-1] if out else ""
            print(f"[{'ok' if ok else 'FAIL'}] {p.name}: {script}: {last}")
            if not ok:
                failures.append(f"{p.name}: {script}")
                for line in out.splitlines()[:40]:
                    print(f"      {line}")

    contracts = REPO / "contracts"
    if (contracts / "tests").is_dir():
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=contracts,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        out = (proc.stdout + proc.stderr).strip()
        last = out.splitlines()[-1] if out else ""
        print(f"[{'ok' if proc.returncode == 0 else 'FAIL'}] contracts: unit tests: {last}")
        if proc.returncode != 0:
            failures.append("contracts: unit tests")
            for line in out.splitlines()[-30:]:
                print(f"      {line}")

    owner: dict[str, str] = {}
    for p in projs:
        for n in skill_names(p):
            if n in owner:
                failures.append(f"duplicate skill name `{n}` in {owner[n]} and {p.name}")
                print(f"[FAIL] duplicate skill name `{n}` in {owner[n]} and {p.name}")
            owner[n] = p.name

    for p in projs:
        own = skill_names(p)
        for n in external(p):
            if n in own:
                failures.append(f"{p.name}: external_skills.txt lists its own skill `{n}`")
                print(f"[FAIL] {p.name}: external_skills.txt lists its own skill `{n}`")
            elif n not in owner:
                failures.append(f"{p.name}: external_skills.txt lists unknown skill `{n}`")
                print(f"[FAIL] {p.name}: external_skills.txt lists unknown skill `{n}`")

    total = sum(len(skill_names(p)) for p in projs)
    if failures:
        print(f"\nlint_all: {len(failures)} failure(s) over {len(projs)} project(s), {total} skill(s)")
        return 1
    print(f"\nlint_all: all clean, {len(projs)} project(s), {total} skill(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
