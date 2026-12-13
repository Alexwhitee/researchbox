#!/usr/bin/env python3
"""Install complete ResearchBox skill folders for Claude Code or Codex."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKS = ("router", "research", "paper", "thesis", "presentation")
AGENT_DIRS = {"claude": ".claude/skills", "codex": ".agents/skills"}
WORKFLOW_TOOLS = {
    "experiment-pipeline": ("workflow.py", "workflow_policy.py", "workflow_state.py", "workflow_runs.py",
                            "workflow_claims.py", "workflow_data.py", "workflow_evidence.py", "workflow_layout.py",
                            "contracts/ledger_map.py"),
    "experiment-plan": ("validate_cards.py",),
    "experiment-run": ("run_manifest.py", "shared/runtime_runner.py"),
    "experiment-queue": ("queue_manager.py",),
    "research-idea": ("check_idea_report.py", "idea_run.py", "idea_evidence.py"),
    "result-audit": ("comparison_audit.py", "audit_scan.py"),
    "result-to-claim": ("claim_ledger.py",),
}


def differences(source, target):
    capability = {"result-audit": "paired comparison", "experiment-run": "manifest validation",
                  "result-to-claim": "claim validation"}.get(source.name, "managed workflow")
    for tool in WORKFLOW_TOOLS.get(source.name, ()):
        installed = target / "scripts" / tool
        canonical = ROOT / tool if tool.startswith("contracts/") else source / "scripts" / tool
        if not installed.is_file():
            issue = "missing"
        elif installed.read_bytes() != canonical.read_bytes():
            issue = "different (compatibility unknown)"
        else:
            continue
        yield f"{source.name}: {installed} {issue}, affects {capability}. Install matching tools in a clean directory."


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=AGENT_DIRS, default="codex")
    parser.add_argument("--pack", choices=PACKS, action="append", help="repeat to select packs (default: all)")
    parser.add_argument("--skills-dir", type=Path, help="override the agent's skills directory")
    parser.add_argument("--list", action="store_true", help="show selected skills without copying")
    parser.add_argument("--strict-compat", action="store_true",
                        help="fail before copying if a retained workflow tool is missing or differs")
    args = parser.parse_args()

    dest = (args.skills_dir or Path.home() / AGENT_DIRS[args.agent]).expanduser()
    sources = [
        (pack, skill.parent)
        for pack in dict.fromkeys(args.pack or PACKS)
        for skill in sorted((ROOT / pack / "skills").glob("*/SKILL.md"))
    ]
    if args.list:
        for pack, source in sources:
            print(f"{pack}/{source.name}")
        return 0

    dest = dest.resolve()
    if any(dest.is_relative_to(source.resolve()) for _, source in sources):
        parser.error("the installation directory cannot be inside a source skill")
    if args.strict_compat:
        issues = [issue for _, source in sources if (dest / source.name).exists() or (dest / source.name).is_symlink()
                  for issue in differences(source, dest / source.name)]
        if issues:
            for issue in issues:
                print(f"error: {issue}", file=sys.stderr)
            return 1
    dest.mkdir(parents=True, exist_ok=True)
    ignored = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".DS_Store", "*.pyc", ".env", ".env.*",
                                     ".git", ".venv", "node_modules")
    for _, source in sources:
        target = dest / source.name
        # Reserve the name before copying so concurrent installs cannot overwrite each other.
        try:
            target.mkdir()
        except FileExistsError:
            print(f"kept existing {target}")
            for issue in differences(source, target):
                print(f"warning: {issue}", file=sys.stderr)
                if args.strict_compat:
                    return 1
            continue

        def ignore_copy(path, names):
            directory = Path(path)
            excluded = ignored(path, names) | {name for name in names if (directory / name).is_symlink()}
            if directory == source:
                excluded.add("SKILL.md")
            return excluded

        try:
            # Publish the entry point last so the agent never discovers a partial copy.
            shutil.copytree(source, target, dirs_exist_ok=True, ignore=ignore_copy)
            if source.name == "experiment-pipeline":
                contracts = target / "scripts" / "contracts"
                contracts.mkdir(parents=True, exist_ok=True)
                for name in ("ledger_map.py", "PAPER_CONTRACT.md", "CLAIM_LEDGER.md", "FIDELITY.md"):
                    shutil.copy2(ROOT / "contracts" / name, contracts / name)
            pending = target / ".SKILL.md.installing"
            shutil.copy2(source / "SKILL.md", pending)
            pending.rename(target / "SKILL.md")
        except (OSError, KeyboardInterrupt):
            shutil.rmtree(target)
            raise
        print(f"installed {target}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError as exc:
        sys.exit(f"install failed: {exc}")
