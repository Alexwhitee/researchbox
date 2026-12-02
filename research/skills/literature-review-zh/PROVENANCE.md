# Provenance: literature-review-zh

## Sources

| Project | Path | Use |
|---|---|---|
| ChineseResearchLaTeX-子集 | `skills/research-literature-review/` | adapted: writing guide, section templates, query and scoring prompts, LaTeX/BST/CSL assets, 8 stdlib scripts |
| scholaraio | `.claude/skills/research-gap`, `.claude/skills/literature-review` | method only (five gap dimensions, gap types, report structure; manual vs fast mode, skeleton critic review, format choice); rewritten, no code or CLI steps copied |

## Taken

- `references/expert-review-writing.md`, `references/review-tex-section-templates.md` (the compile/render paragraph rewritten), `references/ai_query_generation_prompt.md`, `references/ai_scoring_prompt.md` (config keys removed).
- `assets/latex-template/*` copied unchanged.
- Scripts: `validate_review_tex`, `validate_subtopic_count`, `validate_no_process_leakage`, `validate_citation_distribution`, `validate_counts`, `build_evidence_cards`, `build_reference_bib_from_papers`, `generate_bibtex`.

## Local changes

- `validate_counts.py`: no longer needs `config.yaml` or PyYAML; thresholds come from `--min-words/--max-words/--min-cites/--max-cites` (0 = no limit); `review_level` removed.
- All scripts: stdout/stderr forced to UTF-8 so emoji/CJK output does not crash on GBK Windows consoles (found by running them under `python -I`).
- `build_evidence_cards.py`: raw docstring (SyntaxWarning).
- `build_reference_bib_from_papers.py`: header records the input file name, not the absolute path.
- New: `references/gap-mode.md`, `references/workflow.md`, `tests/` with fixtures and 8 tests.

## Original

SKILL.md, the three-mode structure, the routing to sibling skills.

## Left out

The whole `run_pipeline.py` / `pipeline_runner.py` orchestration (82 KB), `config.yaml` tiers and word-budget planning (`plan_word_budget`, `validate_word_budget`), `select_references.py`, `render_review_template.py`, `compile_latex_with_bibtex.py`, `convert_latex_to_word.py`, `multi_language.py`, publishing and cost scripts, `rls.v1` search-skill resolver and the provider scripts (the sibling `literature-search` owns retrieval), the Bensz task-workspace/BAC/bug-report conventions, `multilingual-guide.md` and `output-delivery.md`. Reason: they are tied to the bespoke pipeline and workspace contract and to `research-literature-search`, which is not part of this project; selection, budgeting and compile are now done by the host AI with the sibling skills.

## Tested

`python -I tests/test_scripts.py`: 8 tests pass (every script `--help`, counts pass/fail/missing-file, review.tex vs bib, missing bib key, sub-topic count, process-leak detection, evidence cards, bib generation, no absolute path in output). Run on Windows only. Not tested: LaTeX compile and Word export (no TeX or pandoc here), end-to-end use with `literature-search`.

## Chain integration (2026-11)

- Description: not for writing the 文献综述 chapter inside a Chinese LaTeX thesis from the author's own library (thesis-literature).

## Data interchange

The DeepXiv import mode accepts the official SDK's JSON search envelope and the evidence cache schema of the local 0.2.4 fork at revision `232d95a8e67592114b14b837dec5857d0633e3a6`. The adapter uses the Python standard library and sends no requests. The moved English research mode retains its own provenance under `references/deep-research/`.

## General CS research workflows

The CS comparison table extends ResearchBox's existing evidence cards and comparison workflow, with original handling of version identity, review depth, conflicts and source locators.
