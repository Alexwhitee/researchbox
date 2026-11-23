#!/usr/bin/env python3
"""Entry point: python scripts/run.py --format-file G --paper-file P --out-dir O

Runs the bundled paper_format_agent package from this skill folder; nothing is
installed. Needs python-docx and lxml (see ../requirements.txt).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

try:
    import docx  # noqa: F401
    import lxml  # noqa: F401
except ImportError as exc:  # pragma: no cover
    sys.stderr.write(
        f"Missing dependency ({exc.name}). Install with:\n"
        f"  python -m pip install -r \"{HERE.parent / 'requirements.txt'}\"\n"
        "Prefer a virtual environment (python -m venv .venv) over the global interpreter.\n"
    )
    raise SystemExit(3)

from paper_format_agent.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
