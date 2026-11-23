# Forensic consistency audit

## Table of contents

1. Role and isolation
2. Evidence statuses
3. Audit layers
4. Audit record
5. Handling in the synthesis
6. Avoid

## 1. Role and isolation

Run after every reviewer report is frozen and before the synthesis is written. The
audit catches deterministic internal failures that independent reviewers reading for
claim-level problems may miss. It is not a fourth reviewer and creates no consensus
concern.

- Run it in a separate pass; do not show results to reviewers.
- Do not edit frozen reviewer reports after the audit.
- Do not call an audit finding consensus unless at least two frozen reports
  independently raised the same issue.
- If the audit finds a blocking error no reviewer saw, keep it as an audit finding;
  do not pretend a reviewer found it.

## 2. Evidence statuses

| Status | Meaning |
|---|---|
| `confirmed_internal_error` | arithmetic, ordering, bounds, units, or a direct contradiction proved from the supplied material |
| `aggregation_ambiguity` | the numbers might be valid under another aggregation level that the paper does not define |
| `provenance_gap` | a number, sample count, unit, configuration, or selection rule has no traceable source |
| `suspected_duplication` | repeated rows, values, or text patterns are implausible but not proved to be copy errors |
| `unresolved_input_needed` | raw data or an author fact is required before classifying |
| `not_assessable` | the supplied material cannot support the check |
| `passed` | the check ran and found no inconsistency |

Never raise a suspicion to a confirmed error without arithmetic proof or source data.

## 3. Audit layers

1. Arithmetic and identities: subgroup counts sum to totals; percentages and rates
   recompute; mean minus baseline equals the reported delta; paired differences match
   the compared quantities; ranges contain every reported value; percentages stay in
   0 to 100 and probabilities in 0 to 1; counts are integers; exclusions reconcile.
   Write down the intermediate arithmetic so another reader can repeat it.
2. Metric bounds: first identify the exact definition, aggregation level, denominator,
   positive class, and empty-case rule; then check bounds such as IoU and Dice,
   balanced accuracy, precision-recall relations under a stated denominator, MCC,
   calibration and Brier bounds, distance units. A metric the paper leaves undefined
   is an `aggregation_ambiguity` or `provenance_gap`, not a numerical error.
3. Prose against tables and figures: "highest", "best", "monotonic", "always",
   "every threshold", rank orderings, headline numbers in abstract, results,
   discussion, and conclusion, the same quantity at different precision, table and
   figure calls resolving to the intended object, captions matching visible columns,
   duplicate rows or identical intervals, error bars with compatible variance
   definitions.
4. Aggregation and inferential unit: state the unit at every level (observation,
   image, subject, site, cluster); the roles of training, validation, test, and
   held-out sets; macro versus micro; pairing and nesting across seeds and groups;
   whether resampling treats the correct level; whether near-duplicates narrow an
   interval. A number is auditable only once its aggregation is defined.
5. Provenance and leakage: exact sets for each role, sampling weights, exclusions,
   target data entering training or selection, checkpoint-selection rule, spatial,
   temporal, or hierarchical independence, duplicate audits with thresholds, pilot
   runs and configuration differences, compute budget and run counts when comparative
   claims depend on them.
6. Dispersion and sensitivity: flag, without overclaiming, near-zero variance beside
   large variance, a standard deviation near or above the mean of a bounded metric,
   silently different replicate counts, one influential group flipping an interval,
   suspiciously uniform results across independent runs, a robustness check that
   reuses one seed. Require per-seed or per-unit values before declaring an error.
7. Reproducibility gate: if new experiments are planned, existing code and artifacts
   must first reproduce the existing headline numbers within a stated tolerance. If
   they do not, report the paper as not yet reproducible and stop interpreting new
   runs. A failed gate is a reproducibility finding, not a formatting issue.

## 4. Audit record

```yaml
audit_id: AUD-01
status: confirmed_internal_error
location: Table 3; Results 4.11
claim_pointer: Method A has the lowest score at every threshold.
evidence_pointer: Table 3 values at thresholds 0.6 and 0.7.
check: Recomputed the rank order at all tested thresholds.
result: Method B is lower than Method A at two thresholds.
impact: The narrative claim contradicts the table.
resolution_test: Correct the ranking statement and recheck downstream interpretations.
reviewer_overlap: none identified
```

## 5. Handling in the synthesis

Put confirmed errors, aggregation ambiguities, provenance gaps, and reproducibility
blockers in the synthesis, labeled as audit findings, separate from reviewer
consensus. Add central unresolved ones to the unsupported-claims section. If an audit
result changes how a reviewer concern should be read, say so as an audit-driven
reconciliation instead of rewriting the report.

## 6. Avoid

- arithmetic from domain habit with no supplied values
- calling an undefined aggregation proof of an error
- calling a suspicious dispersion pattern a data-integrity violation without evidence
- replacing reviewer independence with a shared audit
- hiding a confirmed contradiction because no reviewer raised it
- treating a failed reproduction as a presentation issue

Source: nature-skills `nature-reviewer` `references/forensic-consistency-audit.md`
(Apache-2.0), condensed.
