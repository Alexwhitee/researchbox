---
name: venue-evidence-audit
description: >-
  Audits what experimental evidence a target venue expects by reading five to ten recent,
  highly relevant papers from it, then compares their datasets, baselines, metrics, seeds,
  ablations, robustness and efficiency evidence against what the project already has, and
  produces a prioritized evidence-gap matrix (P1, P2, P3, SKIP). Use when the core results exist
  and the user asks what a reviewer at venue X will expect, what experiments are still missing, or
  says 补哪些实验, 目标会议缺什么证据, reviewer risk, completeness check.
metadata:
  stage: audit
---

# Venue Evidence Audit

## Overview

Core results are in, a venue is chosen, and the question is what a reviewer there will expect that the
project cannot yet show. This skill reads a small, dated sample of recent papers from that venue that are
close to the project, extracts the evidence conventions, and turns the differences into an **evidence-gap
matrix** ranked by how much each gap matters to the claims, how risky it is with reviewers, what it would
tell you, and what it costs. Its purpose is as much to stop padding as to find gaps: a common experiment
that does not bear on the claims is skipped.

The audit never redefines the research question, the primary claims or the method. A positioning concern
is reported as a risk, nothing more. Recommendations do not enter any queue by themselves; the author approves.

## When to use

- The main (P0) experiments are substantially complete and the paper is headed to a named venue.
- The user fears reviewer objections ("will they ask for another dataset?") and wants them anticipated.
- A deadline forces a choice of which extra experiments are worth the compute.

## When NOT to use

- Core results do not exist yet: `experiment-plan` first.
- Judging what claims the current results support: `result-to-claim`.
- Venue formatting, page limits, anonymity, checklists: `venue-compliance` (in the paper project).
- A broad survey of a field, or a systematic review: `deep-research` or `sr-screener`.
- Collecting the candidate papers when you have no venue-specific list yet: `literature-search`.
- Checking statistical reporting itself: `stats-audit`.

## Core procedure

1. **Fix the inputs.** The venue and year, the task and method class, the claims as currently worded (with ids),
   and the evidence the project already has per claim. Without a named venue, ask for one.
2. **Pick 5 to 10 papers.** Recent (prefer the latest one or two cycles), same task or research question or
   method class, same venue, highly cited or award-level when that helps. Prefer papers by different
   groups. Search with `literature-search` if a candidate pool is needed. Reuse an existing dated source set
   only if its task, venue, freshness and coverage still fit; search further when expectations have changed.
   Context savings never justify skipping a relevant paper or a negative example.
3. **Record the sample.** For each paper: id, title, venue and year, source link, why it was chosen,
   relevance (HIGH, MEDIUM, LOW), and what was read (abstract only, full text). Record the search date and
   the sources searched. Note uncertainty honestly: an abstract does not show the ablation table.
4. **Extract evidence conventions.** Compare datasets, baselines (how many, which classes), metrics, seed and
   statistical practice, ablations, sensitivity, robustness, generalization, efficiency and complexity,
   qualitative analysis, and figure and table conventions.
5. **Build the gap matrix** (`assets/evidence-gap-matrix.csv`): one row per evidence type with the claims it
   bears on, current status (COMPLETE, PARTIAL, MISSING), venue commonality, claim relevance, reviewer
   risk, expected information gain, estimated cost, recommendation and a reason. See: references/gap-matrix.md
6. **Validate.** `python scripts/gap_matrix_check.py validate GAPS.csv --papers PAPERS.csv` checks the sample
   size, enumerations, and the prioritization rules (a claim-irrelevant gap is P3 or SKIP).
7. **Stop when stable.** Stop when the core expectations, the material gaps and the high-return actions stop
   changing. This is not a systematic review.
8. **Report.** The matrix, the sample with dates, positioning risks, and the short list of P1 actions with their
   cost. Hand P1 and selected P2 items to `experiment-plan` as proposed cards; they need approval and a
   budget before running.

## Output

The paper sample table with search date and sources, the evidence-gap matrix, a short list of positioning risks,
and a recommended action list ordered by priority, each with a reason in one sentence and its estimated cost.

## Boundaries

- Rank gaps by claim relevance, reviewer risk, information gain and cost. Claim relevance dominates venue
  commonality: a common experiment that does not touch the claims is P3 or SKIP.
- Venue evidence may change supporting evaluation or presentation. It never changes the research question,
  the primary claims or the method.
- Report what the papers show, not what a reviewer will certainly do. Expectations at a venue are patterns in a
  small sample.
- Supporting evidence being plentiful is a reason to stop, not to keep adding experiments.
