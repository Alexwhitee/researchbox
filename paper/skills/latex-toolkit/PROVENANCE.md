# Provenance: latex-toolkit

## Sources

| Project | Path | License |
|---|---|---|
| appautomaton/latex-arxiv-SKILL | `.codex/skills/arxiv-paper-writer/scripts/compile_paper.py`, `references/template-usage.md`, `references/bibtex-guide.md`, `references/quality-report.md` | MIT (Copyright (c) 2026 appautomaton) |
| appautomaton/latex-arxiv-SKILL | `.codex/skills/latex-rhythm-refiner/SKILL.md` | MIT (same) |
| paperjury (Yiran Wang) | `references/writing-toolkit.md` (LaTeX-safe edit guards), `references/submission-compliance.md` (anonymity and build guard ideas) | MIT (Copyright (c) 2026 Yiran Wang) |
| Supervisor-Skills (this repository, anchor) | `skills/pre-submission-reviewer/references/latex-rules.md` | CC BY 4.0 (read only; not copied, referenced by skill name) |

## What was taken

- `scripts/compile_paper.py`: the page-count and `\newlabel` parsing helpers (`parse_braced_group`, `parse_label_page`, page report) are adapted from the source `compile_paper.py`. The file keeps the MIT attribution header.
- `references/rhythm-pass.md`: the rhythm principles and the filler replacement list are adapted from `latex-rhythm-refiner`, reorganized and extended.
- `references/template-and-engine.md`: BibTeX hygiene rules and the layout-hygiene list adapted from `bibtex-guide.md`, `template-usage.md` and the Layout Hygiene section of `arxiv-paper-writer/SKILL.md`.
- `references/safe-editing.md`: the "preserve cite, ref, label, math; escape special characters; author-side notes never enter the manuscript" guards are adapted from paperjury's common guards.

## What is original

- Main-file detection, project inspection, engine suggestion, hard-wrap-aware log parsing, `.blg` triage, exit-code contract and graceful no-TeX behaviour in `compile_paper.py`.
- `scripts/verify_edit.py`, `scripts/prose_rhythm.py`, `scripts/pack_arxiv.py`, and `tests/`.
- `references/log-triage.md`, `references/arxiv-packaging.md`, `references/camera-ready.md`.

## Deliberately left out

- The `collaborating-with-claude` and `collaborating-with-gemini` bridge skills from the same source repository (they delegate coding work to other CLIs and are not LaTeX or paper tooling).
- `arxiv_registry.py`, `bootstrap_ieee_review_paper.py`, `validate_paper_issues.py` and the IEEEtran bootstrap: tied to a fixed IEEEtran review-paper workflow; the planning parts live in `survey-paper-writer`.
- paperjury's adversarial review engine and ledger: review is covered by `review-simulator`.
