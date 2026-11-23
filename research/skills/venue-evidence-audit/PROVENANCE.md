# Provenance: venue-evidence-audit

## Sources

| Project | Path | Used for |
|---|---|---|
| build-research-evidence | `.agents/skills/venue-evidence-audit/SKILL.md`, `schemas/venue_gap.schema.json`, `docs/EVIDENCE_COMPLETION_PROTOCOL.md` (venue-audit and completion-queue sections) | sample of 5 to 10 recent relevant papers, search date and sources recorded, evidence types compared, gap matrix fields, P1/P2/P3/SKIP ranking, claim relevance dominates venue commonality, stop when stable, never alter spine, claims or method |

## What was taken

The audit design and the matrix fields and enumerations (status, commonality, relevance, risk, information gain,
cost, recommendation).

## What was adapted

The source runs inside a role-based framework (a context packet from `tools/context_view.py`, orchestrator
authorization, an evidence-completion queue, readiness and freeze gates). None of that framework ships here:
the audit is a procedure plus two CSV files, and the hand-off is "proposed cards for `experiment-plan`".
The schema became a small validator (`scripts/gap_matrix_check.py`) whose rules restate the protocol.

## What is original

`scripts/gap_matrix_check.py`, its tests, the CSV templates and the reading-the-sample guidance.

## Left out

The orchestrator authorization step, the context-view and hash-change reading rules, the evidence-freeze and
Gate 3 approval steps, and the JSON schema itself.

## Tested

`tests/test_gap_matrix_check.py` (7 tests) under `python -I`. No real venue audit was performed.
