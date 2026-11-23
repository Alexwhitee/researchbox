# Provenance: academic-poster

## Sources

| Project | Path | Notes |
|---|---|---|
| scholaraio | `3_科研过程/scholaraio/.claude/skills/poster/SKILL.md` (about 90 lines), plus `draw/` and `document/` read for ideas | The source is thin |

## Honest account of the source

The `poster` source is an outline with no scripts, templates or references: a purpose statement (a poster is a visual argument, not a shortened paper), a default section list (title and one-sentence claim, background, method, evidence, takeaway, references), rules (one central claim, figures and short points over prose, one question per section), and routing to other scholaraio skills. Its `draw` and `document` neighbours drive the scholaraio CLI (`scholaraio diagram`, `scholaraio document inspect`), which is not part of this project; no CLI dependence was copied.

## Taken

The ideas above: claim discipline, visual priority, section skeleton, optimizing for scanability.

## Original

Everything else: the procedure, `references/poster-design.md` (text budget, figure-text balance, layout, delivery and pre-print checks, all stated as rules of thumb), `references/latex-poster.md` (a tikzposter skeleton, not compiled), `scripts/poster_budget.py`, `scripts/build_poster_pptx.py` (JSON spec to an editable PPTX poster, visible placeholders for missing figures, fit warnings), `scripts/check_trace.py` (identical copy of the one in `beamer-talk`), the example under `assets/example/`, and `tests/test_poster.py`.

## Omitted

scholaraio's CLI routes, its workspace layout (`workspace/<name>/...`) and any claim of a dedicated poster renderer.

## Tested

- 4 unit tests (budget and build) pass in a throwaway venv; the example poster was built and then rendered through Microsoft PowerPoint (COM export to PNG) and inspected: columns, headings, a real figure, the placeholder box and the takeaway box laid out correctly at A1 portrait.
- `check_trace.py` run on the built poster against a fixture paper flagged the numbers missing from it.
- Not tested: other sizes visually (A0 landscape, 36x48 in), real posters with many figures, PDF export for printing, the LaTeX skeleton (no TeX available), real conference size and rule requirements.
