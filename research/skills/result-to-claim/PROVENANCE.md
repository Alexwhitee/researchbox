# Provenance: result-to-claim

## Sources

| Project | Path | Used for |
|---|---|---|
| Auto-claude-code-research-in-sleep (subset) | `skills/result-to-claim/SKILL.md`, `skills/shared-references/evidence-precheck.md` is referenced by it but not in the subset | the gate itself: collect results, deterministic evidence pre-check, judgment fields (claim_supported, what supports, what does not, missing evidence, suggested revision, next experiments, confidence), integrity status handling, routing on no / partial / yes, fail-closed rule, never round up |
| build-research-evidence | `docs/EVIDENCE_COMPLETION_PROTOCOL.md`, `schemas/claim_evidence.schema.json` | sufficiency assessed on directness, validity, consistency and confound control without averaging |

## What was taken

The verdict vocabulary, the routing logic and the rules ("a single positive result on one dataset does not
support a general claim", low confidence means inconclusive, record every verdict).

## What was adapted

- The source calls one specific external model service for the judgment, pinned to named models, with an MCP call
  and trace-saving. Replaced by an optional independent reader of any kind, a disclosed self-review
  fallback, and a fail-closed `REVIEW_UNAVAILABLE` (references/routing-and-independence.md).
- The source's evidence pre-check uses a helper resolved from a repository install; replaced by
  `scripts/claim_ledger.py`, which checks pointers, values, scope wording and verdict consistency.
- Source routing named pipeline skills of that project; mapped to this project's skills.

## What is original

`scripts/claim_ledger.py`, its tests, the ledger template and column definitions.

## Left out

The research-wiki update step (nodes, edges, query-pack rebuild, re-ideation suggestion) and the legacy
project-contract paths: they belong to a knowledge-base workflow that this project does not ship. The
`/loop` and `CronCreate` warning is kept only as the one-line rule in references (do not rerun on a timer).

## Tested

`tests/test_claim_ledger.py` (10 tests) under `python -I`. The judgment procedure was not run on a real project.

## Chain integration (2026-11)

- Boundaries: keep plan/contract claim ids, the validated ledger is the read-only hand-off to writing, and a manuscript sentence may not claim more than its row's verdict.


## ResearchBox workflow updates

The correction procedure was informed by the local Research Harness autoresearch-loop. ResearchBox keeps revisions in its existing ledger format and project log.

## General CS research workflows

The optional comparison-report check is original ResearchBox code. It works through the existing evidence pointer and keeps the ledger columns unchanged.
