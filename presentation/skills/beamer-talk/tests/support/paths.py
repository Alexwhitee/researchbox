"""Path shim so the copied tests run against this skill folder alone."""

from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[2]
TESTS_ROOT = SKILL_ROOT / "tests"
SKILLS_ROOT = SKILL_ROOT.parent
REPO_ROOT = SKILL_ROOT
SCRIPT_DIR_ZH = SKILL_ROOT / "scripts"
