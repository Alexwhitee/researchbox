# Provenance: stats-audit

## Sources

| Project | Path | License | Use |
|---|---|---|---|
| nature-skills (subset) | `skills/nature-statistics/SKILL.md` and `references/` (`common-failure-modes.md`, `figure-statistics.md`, `statistical-reporting.md`, `reviewer-checklist.md`) | Apache-2.0 (root `LICENSE`) | Adapted: default stance (independent unit as `n`, transparency before decoration), P0/P1/P2 severity scheme, failure-mode catalogue (pseudoreplication, uncorrected multiplicity, difference-in-significance, ignored dependence, outliers, small samples), figure-legend requirements, reporting-paragraph order, `AUTHOR_INPUT_NEEDED` convention, reviewer-risk phrasing, reply-to-reviewer structure |
| Supervisor-Skills | `skills/benchmark-paper-template/references/experiments.md` | CC BY-NC-SA 4.0 | Read only, to avoid duplication: repetitions, baseline fairness and human-evaluation agreement are referenced by routing to `benchmark-paper-template`, and the statistics-specific points were restated from a reporting angle |
| Supervisor-Skills | `skills/figure-designer/references/experimental-results.md` | CC BY-NC-SA 4.0 | Read only: error-bar and honest-axis points are left to `figure-designer`; this skill covers only what a figure must state statistically |

## What was taken

Structure and ideas from the Apache-2.0 source, rewritten for CS and AI
authors and restated in new wording. Life-science specifics (animal and cell
hierarchies, journal-specific reporting forms and checklists, Nature
Portfolio requirements) were kept to a single row of examples in
`design-and-unit.md` and one template note.

## Original in this skill

- All of `ml-reporting.md`: seeds and run counts, SD vs SE vs CI for runs and
  for items, judging a benchmark gain against noise, paired analyses for
  shared test items, validation versus test use, contamination and leakage,
  tuning-budget parity, LLM and human evaluation reporting, table conventions,
  reproducibility statement.
- The ML-specific failure modes and templates in `failure-modes.md` and
  `templates.md`.
- The `SKILL.md` workflow and output format.

## Left out on purpose

- Nature, Nature Machine Intelligence and other journal-specific requirement
  files, reporting-summary forms and `nature-shared` consistency sweeps: tied
  to one publisher, and venue rules belong in `venue-compliance`.
- Clinical, regulatory and trial-design statistics (CONSORT, ARRIVE and
  similar): out of scope for a CS-first audience.
- Nothing taken from `academic-research-skills` or `oral-paper-skill`.

## nature-skills integration

- Adapted [nature-article-requirements.md](https://github.com/Yuan1z0825/nature-skills/blob/14ca69710cae192325395a380e9cdd4ae5d9d0c8/skills/nature-statistics/references/nature-article-requirements.md) under the upstream Apache-2.0 license.
