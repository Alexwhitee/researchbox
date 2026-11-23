# Ledger and verdicts

## Table of contents

1. Columns
2. Verdict definitions
3. Sufficiency: four dimensions
4. What the validator enforces
5. Worked rows

## 1. Columns

`assets/claim-ledger.template.csv` has one row per claim.

| Column | Meaning |
|---|---|
| `claim_id` | stable id, for example C1 |
| `claim` | the claim exactly as intended or drafted |
| `n_datasets`, `n_seeds` | what was actually run for this claim (integers) |
| `value` | the headline number cited for the claim, as written (optional but expected for numeric claims) |
| `evidence_pointer` | file path relative to the results root, optionally `path#key` or `path:line` |
| `raw_output_read` | `Y` if the reviewer opened the raw output, otherwise `N` |
| `eval_type` | `real_gt`, `synthetic_proxy`, `self_supervised_proxy`, `simulation_only`, `human_eval` (from `result-audit`) |
| `integrity_status` | `pass`, `warn`, `fail`, `unavailable` |
| `verdict` | `yes`, `partial`, `no`, or `REVIEW_UNAVAILABLE` when a requested independent reader did not answer |
| `confidence` | `high`, `medium`, `low` |
| `supports` | what the data actually shows |
| `does_not_support` | where the data falls short of the claim |
| `missing_evidence` | specific gaps |
| `revision` | strengthen, weaken or reframe, with suggested wording |
| `next_step` | experiments or actions, routed to a sibling skill |
| `reason` | for `no`: why (for example `evidence_not_found`, `contradicted`, `out_of_scope`) |

## 2. Verdict definitions

- **yes**: the evidence supports the claim as worded, in the scope worded, from a valid and fairly
  evaluated run, and the confidence is medium or high.
- **partial**: the evidence supports a narrower claim than the one worded. Say which narrower claim.
- **no**: the evidence does not support the claim, contradicts it, or the cited evidence does not exist.

Verdicts about claims whose evaluation is a proxy are capped by the claim ceiling of the evaluation type:
a `synthetic_proxy` evaluation can support "proxy consistency", not a performance claim.

## 3. Sufficiency: four dimensions

When judging a claim that rests on several runs, assess each separately and do not average:

1. **Directness**: does the experiment measure the property the claim names, or a proxy for it?
2. **Validity**: is the evaluation correct, leak-free, on the right data?
3. **Consistency**: do repeated runs, seeds and settings agree, or does the effect appear only in one?
4. **Confound control**: could something other than the hypothesised factor explain the difference?

Missing primary evidence, an invalid evaluation or an unfair baseline makes the claim insufficient,
whatever the other three say. A method that works does not by itself make its claims supported.

## 4. What the validator enforces

`scripts/claim_ledger.py validate` returns errors (exit 1) for:

- verdict not in `yes`, `partial`, `no` (or `REVIEW_UNAVAILABLE`, which skips the remaining checks for that row); confidence not in `high`, `medium`, `low`
- `yes` or `partial` without `evidence_pointer`, or with `raw_output_read` not `Y`
- a pointer to a file that does not exist under `--root`
- a cited `value` that does not occur in the pointed file
- `no` without a `reason`
- `yes` with confidence `low`
- `integrity_status` of `fail` with confidence other than `low`, or with verdict `yes`
- `eval_type` of `synthetic_proxy` or `self_supervised_proxy` with verdict `yes` and no revision text

and warnings (printed, exit 0 unless `--strict`) for:

- claim wording with scope words (comprehensive, extensive, robust, general, across, always) where
  `n_datasets` is below 2 or `n_seeds` below 3
- `partial` with an empty `does_not_support` or `revision`
- `integrity_status` `unavailable` with a `yes` verdict (provisional)
- `next_step` empty on `partial` and `no`

Exit codes: 0 clean, 1 errors (or warnings under `--strict`), 2 usage or file error.

## 5. Worked rows

A supported, scoped claim:

`C1,"Method X improves accuracy over baseline Y on benchmark Z",1,5,85.3,results/main.json#acc,Y,real_gt,pass,yes,medium,...`

The same claim reworded to "robustly improves across settings" with `n_datasets=1`, `n_seeds=5` draws a scope
warning: the evidence supports the narrower wording.

A claim whose number is not in the cited file is not debated. The validator checks any `evidence_pointer` that is present, whatever the verdict, so when a `no` is caused by missing evidence leave `evidence_pointer` and `value` empty (state the claimed number in `claim` and the gap in `reason`); a row that keeps a pointer it cannot resolve is rejected:

`C2,"Latency is halved",1,3,0.5x,results/latency.json,Y,real_gt,pass,no,low,...,reason=evidence_not_found`
