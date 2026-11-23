# Provenance: survey-paper-writer

## Sources

| Project | Path | License |
|---|---|---|
| appautomaton/latex-arxiv-SKILL | `.codex/skills/arxiv-paper-writer/SKILL.md`, `references/research-workflow.md`, `writing-style.md`, `visual-templates.md`, `citation-workflow.md`, `assets/paper-plan-template.md`, `assets/literature-notes-template.md`, `assets/paper-issues-template.csv`, `scripts/create_paper_plan.py`, `scripts/validate_paper_issues.py` | MIT (Copyright (c) 2026 appautomaton) |
| Supervisor-Skills (this repository, anchor) | `skills/paper-writer/references/` (evidence discipline, verification ladder), `skills/deep-research/` | CC BY-NC-SA 4.0 (project license; read for alignment, text not copied) |

## What was taken

- The gated workflow (plan, user confirmation, issues CSV as execution contract), the issues CSV schema and status model, from `arxiv-paper-writer`; reimplemented as `scripts/survey_scaffold.py`, which keeps the MIT attribution header.
- The literature-notes entry fields and the plan template sections, adapted and extended with scope rules, contribution claim and taxonomy tables.
- The citation-density rule (no three consecutive sentences without a citation), recency target idea, per-section citation targets and the visual trigger table, adapted into `survey_check.py`, `survey-writing.md` and `comparison-and-visuals.md`.
- The verification protocol (search by title, author, year; open the source page; add to the bibliography only after) adapted into `evidence-and-citations.md`.

## What is original

- Genre framing (survey as organization and judgment), scope and contribution-claim procedure, taxonomy design and testing (`scope-and-taxonomy.md`).
- Screening log, verification states, and note-honesty rules (`literature-notes.md`).
- The quality gate list and `survey_check.py` signals (keys versus `.bib`, section counts, uncited runs, recency, author concentration, duplicates, missing fields) (`quality-gate.md`, `scripts/survey_check.py`).
- Tests under `tests/`.

## Deliberately left out

- The IEEEtran class (`IEEEtran.cls`, 288 KB, LaTeX Project Public License, not MIT) and `main.template.tex`: the skill is template-agnostic and the venue kit is the authority. Authors needing IEEEtran can take it from CTAN.
- `arxiv_registry.py` (arXiv metadata cache) and `bootstrap_ieee_review_paper.py`: tied to a fixed IEEEtran workflow and to network scraping. Retrieval is routed to `deep-research`; bibliography audit to `reference-verifier`.
- Fixed numeric targets from the source (60 to 80 citations, 6 to 10 pages): they suit one arXiv review format, not every survey.
