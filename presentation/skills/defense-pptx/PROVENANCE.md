# Provenance: defense-pptx

## Sources

| Project | Path | Notes |
|---|---|---|
| thesis-defense-pptx-skill | `4_论文汇报展示/thesis-defense-pptx-skill/skills/thesis-defense-pptx/` and `examples/minimal_markdown/` | SKILL.md, scripts (3 PowerShell, 5 Python), `references/pptx_quality_gate.md`, requirements |

## Taken

All scripts and the quality-gate reference unchanged: `clone_template_deck.ps1`, `export_pptx_png.ps1`, `inspect_pptx_overflow.ps1`, `dump_pptx_content.py`, `extract_thesis_context.py`, `make_contact_sheet.py`, `pptx_template_tools.py`, `scan_pptx_text.py`.
The workflow and principles of the source SKILL.md (template is the source of truth, figure allow-list, one message per slide, visual gate).

## Adapted

- SKILL.md rewritten into the project format (routing, dependencies, boundaries); the two "Script Usage" blocks and iteration tips were folded into the procedure.
- `examples/minimal_markdown`: the two scripts located the toolkit through the old repo layout (`skills/thesis-defense-pptx/scripts`); repointed to this skill's `scripts/`. The `expected/` preview PNGs and the sample template PPTX were not shipped (the example regenerates the template); generated files are not kept.

## Original

- `scripts/estimate_overflow.py`: cross-platform, python-pptx-only overflow estimate (CJK width heuristic) as the fallback for machines without PowerPoint; the source only had the COM check.
- `scripts/check_trace.py` and the trace step (identical copy of the one in `beamer-talk` / `academic-poster`).
- `tests/test_defense_pptx.py`.

## Omitted

Repository files (README variants, COMMERCIAL.md, CONTRIBUTING, NOTICE, LICENSE), the real university template `.pptx` under `examples/templates/` (kept out: it is an institution's template; the example builds its own).

## Tested

- Run on Windows with Microsoft PowerPoint actually present: `examples/minimal_markdown/run_example.py` end to end (template build, 4-slide deck, dump, scan, PNG export through COM, contact sheet), `clone_template_deck.ps1` (`-SlideSequence "1,2,2,4"` gave 4 slides), `inspect_pptx_overflow.ps1` (0 overflows on the example).
- `estimate_overflow.py` and `check_trace.py` (on .pptx, with a planted wrong number) via `tests/`, 3 tests pass in a throwaway venv.
- `extract_thesis_context.py` on a small LaTeX project fixture.
- Not tested: a real institutional template, large decks, a PDF thesis input, behaviour on macOS/Linux, PowerPoint with add-ins that block COM.
