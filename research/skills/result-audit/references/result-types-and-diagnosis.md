# Result types and diagnosis

## Table of contents

1. Formal versus preliminary evidence
2. Validity and fairness checks
3. The seven result types
4. Failure levels
5. The diagnosis record
6. Several related runs in one audit

## 1. Formal versus preliminary evidence

Only a run that was planned as a scientific experiment, has a complete manifest (command, commit, seed,
environment, logs) and was audited from raw evidence can count as **formal claim evidence**. Cheap
screening runs, pilots, tuning runs and anything run without a manifest are `PRELIMINARY_NON_PAPER`: they
inform design, they do not support claims, and no metric value upgrades them. Never relabel a preliminary
result to get it into a claim.

## 2. Validity and fairness checks

Read raw metrics and relevant logs, then answer:

- **Valid?** `valid`, `invalid` or `uncertain`. Did the intended evaluation actually run on the intended data?
- **Converged?** `converged`, `not_converged`, `unstable`, `unknown`, `not_applicable`.
- **Baseline fairness.** `fair`, `unfair`, `uncertain`, `not_applicable`. Same data and splits, comparable
  tuning effort and compute, same preprocessing, baselines reproduced or taken from a paper (say which).
- **Seeds and statistics.** How many seeds, were failed seeds kept in the table, is a spread reported.
  Reporting rules belong to `stats-audit`.
- **Leakage.** Overlap between train and test, test set used for selection, normalization statistics fitted
  on test data, future information in features. Suspiciously high performance is usually leakage; a
  surprising result needs `safe-debug` (abnormal result mode) before it is trusted either way.
- **Missing artifacts.** Logs, checkpoints, predictions or configs that a claim relies on but that are absent.

Missing primary evidence, an invalid evaluation or an unfair baseline are hard failures for any claim that
depends on the run.

## 3. The seven result types

Assign exactly one per run.

| Type | Meaning |
|---|---|
| `SUPPORTING` | valid run whose outcome agrees with the hypothesis |
| `FALSIFYING` | valid, fair run whose outcome contradicts the hypothesis |
| `BOUNDARY` | valid run showing where the effect stops holding |
| `NULL` | valid run with no detectable effect; keep an explicit statement of what it still teaches |
| `CONFOUNDING` | outcome cannot be attributed to the hypothesis because something else changed |
| `IMPLEMENTATION_FAILURE` | the run did not execute what was intended; not evidence about the hypothesis |
| `INCONCLUSIVE` | valid but too weak, noisy or incomplete to point either way |

A NULL, FALSIFYING or BOUNDARY result is kept and recorded; it is not deleted and is not a reason to tune
until something works.

## 4. Failure levels

- `NONE`: nothing failed.
- `F1_EXECUTION`: execution failure. Recommend debugging (`safe-debug`) or a rerun. Not evidence against the idea.
- `F2_METHOD`: a valid realization that failed. Name which design dimensions are implicated before
  recommending refinement.
- `F3_HYPOTHESIS_RISK`: not declared in an individual run record. It is a judgment made across several
  valid F2 results by whoever owns the plan, usually through `experiment-plan`.

## 5. The diagnosis record

Per run, write these fields (see `assets/audit-report.template.md`):

`result_type`, `experiment_validity`, `convergence_status`, `baseline_fairness`, `primary_observation`,
`claim_impact` (which claims it supports, weakens or leaves alone), `performance_value`, `scientific_value`,
`confidence` (low, medium, high), `suspected_causes`, `unresolved_confounders`, `failure_level`, and one
finite `recommended_action` from: accept, full evaluation, debug, tune, run a diagnostic, refine the
method, reject the candidate, keep as boundary evidence, escalate hypothesis risk, stop.

The recommendation is advice. The audit does not change code, method, queue, budget or claim status.

## 6. Several related runs in one audit

Related, pre-approved runs may share one audit sitting, but inspect every manifest and keep a separate record
per run. Keep failed seeds, negative results and required statistical checks in the record. When
aggregating across runs to see what a claim has, assess four things without averaging them:
directness, validity, consistency and confound control. Any one failing is a gap.
