"""Make the skill's scripts/ directory importable (citecheck, review_alignment)."""
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
for p in (SCRIPTS, SCRIPTS / "review_alignment"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
