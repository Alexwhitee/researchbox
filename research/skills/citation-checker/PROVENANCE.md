# Provenance: citation-checker

## Sources

| Project | Path | Used for |
|---|---|---|
| CiteCheck | `CiteCheck/src/citecheck/`, `tests/`, `skills/citecheck/SKILL.md`, `references/` | CLI (parser, BibTeX/PDF parsing, verifier, reporter), 7 test files, the four reference prompts and rules |
| ChineseResearchLaTeX-子集 | `skills/research-citation-check/` (SKILL.md, `scripts/paragraph_analyzer.py`, `bib_utils.py`, `run_ai_alignment.py`, `config.yaml`) | semantic alignment procedure, P0/P1/P2 error classes, "do not change unless fatal" rule, citation and sentence extraction |
| scipilot-cite-skill | `SKILL.md` (read only) | evidence-ledger idea: nothing is reported as verified without a record |
| scholaraio | `.claude/skills/citation-check/SKILL.md` (read only, idea only) | the hallucination / wrong-paper / metadata-error pattern list |

## Taken verbatim

- `scripts/citecheck/` parser, `bibtex_parser.py`, `pdf_parser.py`, `models.py`, `__main__.py`.
- `scripts/review_alignment/paragraph_analyzer.py`, `bib_utils.py`.
- `references/format-check-rules.md`, `thematic-scoring-prompt.md`, `semantic-matching-prompt.md`, `api-reference.md` (each with the small edits listed below).
- Six of the seven source test files (`test_parser*.py`, `test_pdf_parser*.py`, `test_reporter.py`, `test_cli_and_main.py`); `test_matcher_and_verifier.py` with three edits.

## Adapted

- `verifier.py`: the source accepted the **first search hit** as proof a reference exists, so an invented paper was reported as found whenever a source returned any result. Now every hit is graded against the reference title/DOI into `verified / needs_review / unverified / check_failed`; non-200 responses count as source errors, not "no results"; titles with Chinese characters are comparable (character bigrams); the Google Scholar and generic web-search scrapers were removed (they treated "some title words appear on the page" as existence).
- `reporter.py` and `cli.py`: report the four statuses and list rejected near-misses; new `--json` output (one status per reference, `not_checked` when online checks were skipped); new `--skip-thematic`.
- `matcher.py`: no more silent `OPENAI_API_KEY` environment fallback (paper text goes to an external service only with an explicit `--api-key`); heuristic reasons are prefixed `[heuristic]`; the hard-coded biomedical keywords (`bioasq`, `biomistral`) of the original author's paper were removed.
- `references/`: the verification flow now says unverified / check_failed instead of "try Google Scholar", semantic and thematic prompts say the agent judges, and the Google Scholar section of `api-reference.md` explains why scripts do not use it.
- `review_alignment/prepare_alignment.py` is a trimmed replacement for `run_ai_alignment.py`: no config file, no dependency on the `research-literature-review` render skill, no `.check-review-alignment` work directory, no rendering; adds an evidence level per cited paper (`pdf_excerpt / abstract / title_only / none`) so title-only evidence cannot support a verdict.
- The P0/P1/P2 policy from `config.yaml` became `references/alignment-check.md`, with the added rules that text is edited only with the author's go-ahead, and that `cannot_check` is a first-class verdict.

## Original

`SKILL.md`, `references/verification-statuses.md`, `references/alignment-check.md`, `scripts/run_citecheck.py`, `tests/test_verification_gate.py`, `tests/test_prepare_alignment.py`, `tests/conftest.py`, `requirements.txt`.

## Omitted

- CiteCheck: packaging (`pyproject.toml`, plugin manifests, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), READMEs, promo assets, the two example transcripts (they describe the old CLI flow).
- research-citation-check: PDF/Word rendering through `research-literature-review`, `runtime_utils.py`, `config.yaml`, the `bensz-collect-bugs` reporting machinery, the `.bensz-api` work-directory convention.
- scholaraio `citation-check`: depends on the scholaraio library and its CLI, which are not part of this project.
- scipilot-cite-skill: its search-and-insert pipeline belongs to `literature-search`.

## Chain integration (2026-11)

- Boundaries: its semantic check rests on PDF excerpt or abstract evidence at most; sentence-level verdicts with quoted evidence belong to integrity-audit.


## Merged skill: reference-verifier

Merged into `citation-checker` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `reference-verifier`.

## Provenance: reference-verifier

### Sources

| Project | Path | License | Use |
|---|---|---|---|
| nature-skills (subset) | `skills/nature-ref-verifier/SKILL.md`, `references/common-patterns.md` | Apache-2.0 (root `LICENSE`) | Adapted: field-level comparison matrix, severity tiers, error patterns (volume-year vs DOI-year, author order and omission, page drift, article-number letter confusion, DOI pointing to another paper, Early Access drift), Crossref-DOI-first ordering, known-limits list |
| nature-skills (subset) | `skills/nature-academic-search/references/workflows/wf2-citation-verification.md`, `source-tiers.md`, `ris-bibtex-format.md` | Apache-2.0 | Adapted: source tiers and fallback routing, status vocabulary, BibTeX field templates |
| latex-arxiv-SKILL | `.codex/skills/arxiv-paper-writer/references/bibtex-guide.md`, `citation-workflow.md`, `scripts/validate_paper_issues.py`, `scripts/arxiv_registry.py` | MIT (root `LICENSE`, Copyright (c) 2026 appautomaton) | Adapted: key convention, required fields per type, brace and escaping rules, `.tex` cite-key cross-check idea, arXiv API endpoint and `eprint` convention. No code copied |
| Supervisor-Skills | `skills/paper-writer/references/verification-ladder.md` | CC BY-NC-SA 4.0 | Discipline this skill operationalises: independent verification, honest degradation, grey zone means unused |

### What was taken

Concepts, taxonomies and field conventions from the sources above, rewritten
in this project's structure. All wording in `SKILL.md` and `references/` is
original text. Examples quoted from the source tables (named authors or
papers) were not carried over.

### Original in this skill

- `scripts/bibcheck.py`: written from scratch (BibTeX parser, offline hygiene
  rules, duplicate detection, Crossref and arXiv comparison, status
  classification, Markdown and JSON reports, LaTeX cite cross-check). Uses
  only the standard library. Sends a generic User-Agent and no personal data.
  License: same as the project, CC BY-NC-SA 4.0.
- Conflict codes, tolerances, status model and the safe-fix policy.

### Left out on purpose

- Zotero read and write paths, CNKI and IEEE Xplore lookups, and MCP-server
  integrations from `nature-skills`: environment-specific, not portable to a
  stdlib-only script.
- RIS and EndNote conversion: not part of auditing a `.bib`.
- Paper-plan CSV, issue tracking and compile scripts from `latex-arxiv-SKILL`:
  belong to a build workflow (`latex-toolkit`), not to verification.
- Nothing taken from `academic-research-skills` or `oral-paper-skill`.
