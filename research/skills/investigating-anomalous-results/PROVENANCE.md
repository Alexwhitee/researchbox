# Provenance: investigating-anomalous-results

## Sources

| Project | Path | Used for |
|---|---|---|
| science-superpowers (subset) | `skills/investigating-anomalous-results/SKILL.md` | the whole discipline: iron law, four phases (characterize, pattern analysis, hypothesis and test, resolution), red flags, rationalizations |

## What was taken

The substance of the source skill, kept close to it: the iron law, the procedure, the tables and the red flags.

## What was adapted

Frontmatter, `metadata.stage`, a `When NOT to use` section routed to siblings (`safe-debug` for plain crashes, `result-audit` for evaluation audits), references to pre-registration changed to 'planned before the data were seen', an Output section.

## What is original

`scripts/stage_probe.py`: a stdlib CSV profiler that prints per-stage row counts and column summaries and flags mean jumps above 10x between stages, supporting the Phase 1 stage-by-stage instrumentation; `tests/test_stage_probe.py`.

## Left out

The Related Skills section (pointers to skills that are not part of this project).

## Tested

`tests/test_stage_probe.py` (4 tests) under `python -I`.

## Chain integration (2026-11)

- Description trigger 复现失败 changed to 复跑结果对不上, for the same reason.
