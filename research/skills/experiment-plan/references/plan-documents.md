# 目录 / Table of contents

1. EXPERIMENT_PLAN.md
2. EXPERIMENT_TRACKER.md
3. Where files go

## 1. EXPERIMENT_PLAN.md

```markdown
# Experiment Plan

**Problem**: ...
**Method thesis** (one sentence): ...
**Date**: ...

## Claim map
| Claim | Why it matters | Minimum convincing evidence | Anti-claim | Linked cards |
|---|---|---|---|---|

## Paper storyline
- Main paper must prove:
- Appendix can support:
- Experiments intentionally cut:

## Experiment blocks
### Block 1: <name>
- Claim tested / why this block exists
- Dataset, split, task
- Compared systems / metrics
- Setup details / success criterion / failure interpretation
- Table or figure target
- Priority: P0 / P1 / P2 / P3     Cards: E0001, E0002

## Run order and milestones
| Milestone | Goal | Cards | Stop/go gate | Cost | Risk |
|---|---|---|---|---|---|

## Compute and data budget
- Total estimated GPU-hours (and declared budget):
- Data preparation, human evaluation:
- Biggest bottleneck:

## Risks and mitigations

## Review pass
- Reviewer: second model / person / self-review (state which)
- Questions a hostile reviewer would ask, and the card that answers each:

## Final checklist
- [ ] Main paper tables are covered
- [ ] Novelty is isolated
- [ ] Simplicity is defended
- [ ] Frontier component justified, or explicitly not claimed
- [ ] Must-run separated from nice-to-have
- [ ] validate_cards.py reports ok
```

## 2. EXPERIMENT_TRACKER.md

```markdown
| Run id | Card | Milestone | Purpose | System / variant | Split | Metrics | Priority | Status | Raw output path | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| R001 | E0001 | M0 | sanity | ... | ... | ... | P0 | TODO | | |
```

Keep it compact and execution-oriented. The raw-output column is filled by the execution skill;
a result with no path there cannot be claimed (see `result-audit`).

## 3. Where files go

Default `experiment-plan/` at the project root; keep the project's own convention if it has one.
If the file-write tool fails on a large file, write it in chunks with the shell instead of asking
the user.
