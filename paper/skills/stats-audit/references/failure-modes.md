# Failure modes

## Table of contents

1. How to use this file
2. P0: can undermine a central claim
3. P1: weakens credibility
4. P2: clarity
5. Wording the finding

## 1. How to use this file

Each entry gives the signal in the text, the risk, and the fix. State the
risk neutrally; do not infer intent. When the manuscript lacks the facts to
decide, report the issue as "not assessable" with the question that would
settle it.

## 2. P0: can undermine a central claim

### Pseudoreplication

Signal: `n` is items, images, cells, frames or measurements while the
independent unit is a model run, animal, patient, culture or site.
Risk: intervals too narrow, p values too small.
Fix: analyse at the independent unit, or use a hierarchical or mixed model
that respects it; show the sub-unit spread as a descriptive layer only.

### Single run presented as a result

Signal: one training run per method, no seeds stated, differences of a point
or less described as improvement.
Risk: the gap may be within run-to-run variation, which in many settings is
larger than the claimed gain.
Fix: several independent runs per method with different seeds, report mean and
spread, and compare against the spread.

### Uncorrected multiple comparisons

Signal: many methods, datasets, metrics, ablations, subgroups or time points
compared and the winners highlighted; no family defined.
Risk: some "significant" findings are expected by chance.
Fix: define the family and correct (Holm, Benjamini-Hochberg for many tests),
or label the tests exploratory and the primary comparison prespecified.

### Difference in significance read as significant difference

Signal: "effective on A (p<0.05) but not on B (p>0.05), so the effect depends
on the dataset".
Fix: test the interaction, or compare the effect estimates with intervals.

### Ignored pairing or nesting

Signal: two systems evaluated on the same items, analysed with an unpaired
test; items nested in documents or sites treated as independent.
Fix: paired test or paired bootstrap; cluster-aware analysis.

### Test-set leakage and reuse

Signal: hyperparameters, checkpoints, prompts or early stopping chosen by
test performance; benchmark items present in pretraining or in few-shot
examples; the same test set used for many rounds of design decisions.
Fix: a validation split for selection, test touched once; report contamination
checks; state which set each choice used.

### Unequal tuning effort

Signal: proposed method tuned over a grid, baselines run at default or with
numbers copied from other papers under different settings.
Fix: give each method the same search budget and protocol, or document the
asymmetry and temper the claim.
The ML-specific version of this check is in the ML and CS reporting reference.

### Hidden exclusions and selective reporting

Signal: failed runs, datasets, metrics or seeds not shown; best seed reported;
outlier removal with no rule.
Fix: report all runs or state the prespecified rule, the number excluded, and
a sensitivity analysis.

## 3. P1: weakens credibility

- **Significance-only reporting.** Stars or a threshold with no estimate or
  interval. Add the effect size and its uncertainty, and the exact p value.
- **Small-sample overclaim.** Strong verbs on a handful of runs. Report
  precision honestly, soften the claim, or add runs.
- **Assumptions unchecked.** Parametric test on small or skewed data with no
  rationale. Justify, check, or use a robust or rank-based method.
- **Absence read as no effect.** "No difference" from a non-significant test.
  Use an equivalence test or report the interval and say the data are
  compatible with a range.
- **Association written as mechanism or causation** without a design that
  supports it. Reword.
- **Outlier handling unexplained.** State the rule and its timing.
- **Metric chosen after seeing results,** or many metrics reported with only
  favourable ones in the text.
- **Averages that hide the distribution.** Mean of heterogeneous tasks;
  report per-task results or a distribution.
- **Ranking differences below noise.** Leaderboard order claimed from
  differences smaller than the spread.

## 4. P2: clarity

- Error bars or plus-minus values undefined.
- `n` differs between panels but is stated once, or not stated.
- Stars or `ns` without thresholds, test, or correction status.
- Software, package, version or random-seed handling missing.
- Inconsistent precision for the same quantity across text, tables and
  figures; "SD" and "std" and "SE" used loosely.
- "Confidence interval" used where a prediction interval or a plain
  min-max range is meant.
- Replicate terminology inconsistent across sections.

## 5. Wording the finding

Prefer: "A reviewer may ask whether the interval covers run-to-run variation or
only test-item sampling." "The claim is stronger than the reported evidence."
"Not assessable from the supplied material; please confirm X."

Avoid: "fake significance", "the analysis is wrong", or any wording that
attributes intent.
