---
name: experiment-plan
description: >-
  Turns a stable research idea or method into a claim-driven experiment plan: frozen claims and
  anti-claims, experiment cards that predeclare hypothesis, baselines, metrics, seeds, budget and
  acceptance, rejection and stop conditions, a P0-first run order, and an ablation plan that unlocks
  only after the main result supports the claim. Use when the user asks for an experiment plan,
  ablation matrix, baseline and evaluation protocol, run order or compute budget. 触发于：实验方案、
  实验设计、消融实验规划、基线对比、实验矩阵、算力预算、实验卡片、先跑哪些实验。Also use when comparing existing evidence against a target venue or checking 投稿证据缺口.
metadata:
  stage: plan
---

# Experiment Plan

## Overview

Decide **what to run, in what order, and what result would settle each question** before anything
is run. The unit of the plan is the **experiment card**: one falsifiable hypothesis tied to one
claim, with its baselines, metrics, seeds, budget, and the conditions that end it, all written
down before the result exists. The plan is a claim, evidence, run-order roadmap, not a benchmark
wish list. It plans evidence; it never claims evidence.

Four things the plan must be able to defend: the method solves the anchored problem; the dominant
contribution is real and isolated; the method is no more complex than needed; any frontier-model
component (LLM, VLM, diffusion, RL) is genuinely useful and not decorative.

## When to use

- A method or idea is stable enough that the question is now which experiments to run.
- The user wants an ablation matrix, a baseline and dataset list, an evaluation protocol, a compute
  budget, or a run order.
- Main results passed `result-to-claim` and ablations are now needed (ablation mode).
- Results came back and the plan must be revised (revision mode).

## When NOT to use

- The idea itself is not settled, or the user asks whether it is worth doing: `research-idea`, or
  `research-idea` from the paper project.
- The user wants to launch or implement runs: `experiment-run`; many seeds or configs on a server:
  `experiment-queue`; reproducing an existing repository: `paper-reproduction`.
- The user wants to judge finished results: `result-audit` (integrity) or `result-to-claim`
  (what the results support).
- The user wants statistical reporting reviewed: `stats-audit` (paper project).

## Core procedure

For a venue-specific evidence audit, use the [venue evidence mode](references/venue-evidence-audit/workflow.md).
It accepts the target venue and existing project evidence and can run before planning or before submission.

0. **Load context.** Read what exists: proposal or method notes, earlier results, constraints
   (data, compute, deadline). Derive the rest from the user's message. Ask only for what would
   change the plan: the claim, the compute available, the deadline.
1. **Freeze the claims.** At most two primary claims, each falsifiable. For each write the
   *anti-claim* to rule out (for example "the gain comes only from more parameters") and the
   *minimum convincing evidence* a strong reviewer would accept. See: references/claims-and-storyline.md
   If the author keeps a paper contract with a Claims table (columns `id`, `statement`, `primary`,
   `minimum_convincing_evidence`, `anti_claim`, `where`), start from its rows and keep the ids `C1`, `C2`:
   `result-to-claim` and the manuscript checks key on them, so never renumber.
   For an idea handoff, use the author-selected direction's contract. Copy the
   strongest rival explanation into `anti_claim` and preserve the scope, decision
   threshold and independent test in `minimum_convincing_evidence`. Keep I-numbers
   in planning notes only. A quick rating or pilot result cannot authorize execution.
2. **Build the storyline.** Choose a compact set of experiment blocks (main result, novelty
   isolation, simplicity check, frontier-necessity check, failure analysis), and place each in
   main paper, appendix, or cut. One strong baseline family beats many weak ones.
3. **Write the cards.** One card per experiment, using `assets/experiment-cards.template.json`.
   Every card fixes, before running: hypothesis, changed and controlled variables, datasets,
   baselines, metrics, seed protocol, budget, expected supporting result, falsifying result,
   confounders, dependencies, and the completion contract (acceptance, rejection, stop).
   See: references/experiment-cards.md
4. **Prioritize and order.** Mark cards P0 to P3, place a P0 gate, build milestones (sanity,
   baseline, main, decision, polish) with a stop/go gate each, and total the compute against the
   budget. See: references/priorities-and-run-order.md
5. **Validate.** Run `python scripts/validate_cards.py <cards file>`; fix every error. It rejects
   an approved card with no stop condition, a cheap result labelled as paper evidence, an ablation
   with no unlock condition, dependency cycles, and a budget overrun.
   On a new idea handoff, run with `--strict` as well. Start the formal P0 card
   in `draft` with empty approval. Include the strongest baseline and minimal
   change, controls, failure samples and the inconclusive decision in the plan.
   Keep a separate pilot under `PRELIMINARY_NON_PAPER`.
6. **Hand off for approval.** For a managed project, send the design to `experiment-pipeline`
   before implementation. G2 covers resources and trial scope. G3 or an exact G4 grant covers a formal batch.
   For standalone use, translate an approved card with `python scripts/validate_cards.py PLAN --execution-card E0002`.

## Modes

- **General CS evaluation.** Use the [evaluation protocol](references/evaluation-protocol.md) for comparable algorithm, model or system experiments. Bind the protocol to existing card IDs and choose the controls required by the claim.

- **Protocol amendment.** Preserve the prior card as a dated or committed version. Before running the revised card, record the old and new revision, rationale, which data and metrics were already seen, and which data can still test the new rule. Reapprove through the existing card lifecycle. Keep old outputs and classify post hoc observations as exploratory.

- **Venue evidence mode.** Compare the draft or experiment plan with evidence expected by the target venue, then turn the material gaps into scoped follow-up experiments. [Workflow and validator](references/venue-evidence-audit/workflow.md).

- **Ablation mode.** Runs only when the main result supports the claim (verdict supported or
  partial from `result-to-claim`). Single-variable isolation, reviewer-perspective design, matrix
  choice, feasibility cut. See: references/ablation-mode.md
- **Revision mode.** After results: a card is stopped once its question is decided. Extra runs
  need a named unresolved evidence gap, the information they would add, and their cost; "more
  completeness" is not a reason. If a primary claim is contradicted after fair tests, stop and tell
  the author instead of rewriting the story. See: references/priorities-and-run-order.md

## Output

For a managed ResearchBox project, use the host-provided paths from `workflow.py layout-check` for new
artifacts. Put new plans and cards under the registered `experiments` directory. Follow existing
registrations when revising a plan.

Write to `experiment-plan/` in the project (or the project's own convention):
`EXPERIMENT_PLAN.md` (claim map, storyline, blocks, milestones, budget, risks),
`experiment_cards.json` (the cards, validated) and `EXPERIMENT_TRACKER.md` (one row per run).
Templates and field lists are in `references/plan-documents.md`. Then tell the user:

```
Experiment plan ready.
Must-run (P0): ...        Highest-risk assumption: ...
First three runs: 1. ... 2. ... 3. ...
Budget: P0 = X GPU-hours of Y.   Validator: ok / N errors
Files: experiment-plan/EXPERIMENT_PLAN.md, experiment_cards.json, EXPERIMENT_TRACKER.md
```

## Boundaries

- Every experiment defends a claim; if it would not change a reviewer's belief, cut it.
- Do not invent budgets, data or compute the author does not have; reuse stated constraints.
- Do not fabricate results or expected numbers presented as findings; "expected" fields are
  predictions made in advance, labelled as such.
- Cheap or debug runs are preliminary and never become formal claim evidence.
- This skill plans only. Keep decision provenance, date and scope. Delegated decisions never use a human signature.
- The cards file is JSON (stdlib). YAML works if PyYAML is installed (`requirements.txt`).
