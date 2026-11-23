# 目录 / Table of contents

1. Priorities
2. The P0 gate
3. Milestones and run order
4. Compute and data budget
5. Revision mode
6. Cross-model review and its fallback

## 1. Priorities

| Priority | Meaning | Runs before the P0 gate? |
|---|---|---|
| P0 | the backbone: main result, baselines, decisive isolation of the core claim, sanity and debug runs | yes |
| P1 | strengthens a claim after P0: ablations, robustness, extra datasets that answer a named reviewer question | no |
| P2 | completeness and appendix items | no |
| P3 | optional; never recommended for execution by default | no |

Rank claim relevance above venue convention. A P1 or P2 card needs a named evidence gap to be
promoted; "it would look more complete" does not qualify.

## 2. The P0 gate

Before any P1 or lower card runs, the P0 set is decided: each P0 card is accepted, rejected or
explicitly revised. The author reviews the P0 evidence (with `result-to-claim` and `result-audit`)
and decides to refine, add supporting experiments, or stop. Method convergence, claim support,
evidence sufficiency and submission readiness are four separate states; do not infer one from
another.

## 3. Milestones and run order

1. **Sanity stage:** data pipeline, metric correctness, one quick overfit or toy split.
2. **Baseline stage:** reproduce the strongest baseline(s) under the planned budget.
3. **Main method stage:** the final method on the primary setting.
4. **Decision stage:** the decisive isolation and ablation runs (ablation mode, unlocked).
5. **Polish stage:** robustness, qualitative figures, appendix extras.

For each milestone record the runs, the compute cost, the expected turnaround, a **stop/go gate**
(what result lets you proceed), and the risk with its mitigation. Separate must-run from
nice-to-have; keep scientific decisions serial and parallelize only approved, dependency-independent
runs whose files and budgets do not overlap.

## 4. Compute and data budget

Total the cards: GPU-hours, API cost, human evaluation needs, data preparation, storage
(checkpoints times runs), and the biggest bottleneck. Compare with the declared total; the
validator fails a plan whose summed GPU-hours exceed it. When over budget, propose cuts by
priority and say which claim each cut weakens; never silently drop a card.

## 5. Revision mode

After results exist:

- A card whose acceptance or rejection condition is decided is closed; do not keep running it.
- To extend, write the unresolved evidence gap, the information gain, and the cost on the card or a
  new card, and get approval.
- Never refine the method without a diagnosis of why the result came out as it did
  (`safe-debug` (abnormal result mode) for surprising results). Change one thing and validate it.
- If several fair attempts contradict a primary claim, stop and tell the author; do not change the
  story on your own.
- Record every negative result in the tracker; "removing the component changed nothing" is a
  finding.

## 6. Cross-model review and its fallback

A second reviewer pass (another model, or a person) improves ablation and baseline lists because
it asks the questions a reviewer would. It is optional. When no second model is available, do a
fresh-pass self-review that takes the reviewer's role (list the questions a hostile reviewer would
ask, then check each is covered by a card) and say in the plan that this was a self-review.
