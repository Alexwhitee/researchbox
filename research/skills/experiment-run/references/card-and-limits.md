# Experiment card and execution limits

## 目录

1. What a runnable card contains
2. Reasons to refuse
3. Authority
4. Milestone order and stopping
5. Evidence labels

## 1. What a runnable card contains

| Field | Why the runner needs it |
|---|---|
| `experiment_id`, `card_revision` | identity recorded in the manifest |
| status approved | execution authority; a draft is never run |
| purpose, hypothesis | what the run is for, so scope does not drift |
| datasets, split | data identity |
| baselines, method variant | what is compared, and what changes |
| metrics | what to compute, from real ground truth |
| `seed_protocol` | seeds and repeat count; missing means a PARTIAL manifest |
| estimated budget | GPU-hours or time; the run does not exceed it |
| expected supporting and falsifying results | declared before the run, so the result cannot be re-read to fit |
| stop condition, completion contract | when to stop (checks required, accept and reject conditions) |
| `paper_evidence_eligible` | whether raw metrics are mandatory for the manifest |

A template is in `assets/experiment_card.template.json`. The script reads JSON, or YAML when PyYAML is installed.

## 2. Reasons to refuse

Return the exact blocking field rather than guessing: card is a draft or stale, budget exhausted, a dependency card
not finished, priority not yet eligible, evidence question or claim unspecified, seed protocol absent.

## 3. Authority

For managed work, check the frozen batch in `experiment-pipeline`. A matching earlier grant
can cover these exact commands and costs. Never treat an execution card copied out of its
project as a new grant.

The runner makes bounded engineering choices inside the card: file layout, argument names, batch size to fit memory,
fixing a clear implementation fault. It does not change scientific scope, fairness protocol, comparison, priority,
budget, stop condition or the claim. Uncertain causes of a failure, and any failure that is scientifically meaningful,
go back to whoever owns the plan.

## 4. Milestone order and stopping

Follow the plan's order: sanity, baselines, main method, ablations, polish. Must-run items before nice-to-have.
If a run exceeds twice its estimated time, flag it and move on. Track compute against the budget and warn when it is
near. Stop when the completion contract is decided. More runs require a named unresolved evidence gap, the expected
information gain, the cost, and approval. "More completeness" alone is not a reason.

## 5. Evidence labels

A cheap, proxy or tuning run is labelled preliminary and never promoted to paper evidence. Evaluation type is declared:

| Type | Meaning | Claim ceiling |
|---|---|---|
| `real_gt` | dataset-provided ground truth, or the official evaluation script | full performance claims |
| `synthetic_proxy` | model-generated reference | proxy consistency only |
| `self_supervised_proxy` | no ground truth by design | relative improvement only |
| `simulation_only` | simulated environment | "in simulation" |
| `human_eval` | human judges | subject to inter-rater statistics |
