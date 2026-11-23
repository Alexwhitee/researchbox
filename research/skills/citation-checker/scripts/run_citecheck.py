#!/usr/bin/env python3
"""Entry point: python scripts/run_citecheck.py <paper.tex | project dir | paper.pdf> [options].

Runs from any working directory; makes the bundled `citecheck` package importable.
Typical skill use (the agent judges relevance itself, so skip the heuristics):

  python scripts/run_citecheck.py path/to/project --skip-thematic --skip-semantic \
      -o citation_report.md --json citation_status.json
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from citecheck.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
