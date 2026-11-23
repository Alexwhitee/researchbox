# ML and CS reporting

## Table of contents

1. What must be stated for any reported number
2. Seeds and number of runs
3. Spread: standard deviation, standard error, confidence interval
4. Is a benchmark gain real?
5. Test sets, tuning and leakage
6. Baseline fairness and budget parity
7. LLM and generative evaluation
8. Human evaluation
9. Tables: bold, ranks, averages
10. Reproducibility statement

This file covers what a CS or AI paper must report so a reader can tell signal
from noise. Experiment-suite design for benchmark papers (coverage of models,
RQ-driven analyses) lives in `tech-paper-template`; chart choices live in
`presentation-pipeline` (figure design mode). Neither is repeated here.

## 1. What must be stated for any reported number

- The aggregation: mean, median, best, last checkpoint, or best checkpoint
  chosen on which split.
- Over what: number of independent runs, which seeds control which sources of
  randomness (initialisation, data order, augmentation, dropout, sampling).
- The spread and what it is (section 3).
- The evaluation set and whether it was used for any selection.
- The metric definition and the decoding settings when sampling is involved.

## 2. Seeds and number of runs

- One run is an anecdote. For a claim of improvement, report several
  independent runs per method; state the count. Three to five is a minimum
  that gives a rough spread, more is needed for small gaps or high variance.
- If compute forbids several runs, say so, present the result as preliminary,
  and bound the claim. Do not hide it.
- Seeds should be fixed in advance, not chosen after the fact. Reporting the
  best seed is selective reporting.
- Report which sources of randomness the seed varies. Varying only the
  initialisation understates variance when data order or augmentation also
  matter.
- For deterministic evaluation (greedy decoding, fixed set) the variance lives
  in training and in test-item sampling; say which one the interval covers.
- Do not average over seeds and then test across items as if the averages were
  items.

## 3. Spread: standard deviation, standard error, confidence interval

| Quantity | Answers | Use for |
|---|---|---|
| Standard deviation | How much do individual runs vary | Describing run-to-run variability |
| Standard error | How precisely is the mean estimated (SD over square root of runs) | Mean differences, only with enough runs to estimate it |
| Confidence interval | Range of plausible mean or difference | Comparisons; bootstrap for small, skewed or non-normal samples |
| Min-max or all points | What actually happened | A handful of runs; show every run |

Rules:

- A plus-minus sign without a label is ambiguous. Say SD, SE or 95% CI in the
  caption or table note.
- With very few runs, a standard error or a t-interval is fragile; show the
  individual points.
- Non-overlapping SD bars are not a test; overlapping bars are not proof of no
  difference. Use a paired comparison for the claim itself.
- Say whether the interval reflects run variance, test-item sampling, or both.
  Bootstrapping test items gives item-sampling uncertainty only.

## 4. Is a benchmark gain real?

Compare the gain with the noise, not with zero.

1. Estimate run-to-run spread for the strongest baseline and for the proposed
   method.
2. If the gain is within about one spread, the data do not separate them.
3. For items shared by both systems, use a paired analysis: paired bootstrap
   over items, McNemar for binary correctness, Wilcoxon or paired t on
   per-item differences when appropriate. Report the difference with its
   interval.
4. For several systems or benchmarks, compare with a procedure designed for it
   (rank-based tests across datasets, with post-hoc correction), or report
   per-dataset intervals instead of a single win count.
5. Statistical significance is not importance. Report the effect size and say
   whether the gain matters for the use case.
6. Avoid ranking claims on small differences; "best on 7 of 10 datasets"
   needs the margins and the multiplicity handled.
7. Do not describe one-point gains as large improvements if the baseline
   itself moves by that much across seeds.

## 5. Test sets, tuning and leakage

- Model selection (checkpoint, early stopping, hyperparameters, prompts,
  thresholds) uses a validation set only. State it.
- Touch the test set once per claim. Repeated adjustment against a public test
  set overfits to it; if a held-out or private set exists, use it for the final
  number.
- Report contamination analysis when training data is web-scale or the
  benchmark is public: overlap checks, date cut-offs, canary strings, or
  held-out variants.
- Check preprocessing for leakage: normalisation statistics, feature
  selection, deduplication and splitting done on the full data before the
  split; near-duplicates across splits; temporal ordering ignored.
- Cross-validation: tuning inside folds (nested), folds not used both for
  selection and reporting.
- Few-shot examples and retrieval corpora must not contain test items.

## 6. Baseline fairness and budget parity

- Same data, same preprocessing, same evaluation script, same splits for all
  methods.
- Same tuning budget: number of trials, search space size and compute. Report
  the budget and the best-found configuration for each method.
- Re-run baselines when the setup differs from the paper that reported them;
  copied numbers from a different protocol are not comparable.
- Say which baselines were reproduced and which were taken from the literature.
- Compare at matched cost when cost differs: parameters, FLOPs, latency,
  tokens, number of model calls, wall-clock. A larger or slower method
  winning by a small margin is not a like-for-like win.
- Ablations vary one component at a time against the same tuned reference.
- Report negative or null results for the proposed method where they exist.

## 7. LLM and generative evaluation

- Fix and report sampling temperature, top-p, number of samples, seeds if the
  API allows, model version and access date. API models change; say the date.
- Nondeterministic outputs: repeat and report variance, or state that results
  are single-sample.
- Prompt sensitivity: report more than one template, or the spread over
  paraphrases, when conclusions depend on the prompt.
- LLM-as-judge: name the judge model and prompt; report agreement with human
  labels on a sample; check self-preference when the judge is also a
  compared system; randomise answer order.
- pass@k and similar: state k, the number of samples n, and the estimator.
- Closed-model comparisons against open models need the same prompts and
  budget, or the difference is a protocol effect.

## 8. Human evaluation

- State raters, their qualifications, number per item, instructions,
  compensation level where relevant, and whether raters were blinded to the
  system.
- Report inter-rater agreement with the coefficient named (Cohen's kappa,
  Krippendorff's alpha, intraclass correlation) and its interpretation.
- Treat raters and items as crossed random effects when testing system
  differences, or aggregate per item before testing.
- Report the number of items; a small item set makes any difference fragile.

## 9. Tables: bold, ranks, averages

- Bold means the best value; add a note when "best" differs from "statistically
  indistinguishable from best", and bold all methods inside the noise or say
  the difference is within it.
- Averages across heterogeneous datasets weight them equally; say so, and
  include per-dataset values.
- State the direction of each metric (higher or lower is better).
- Give the same precision to the same quantity everywhere; do not print more
  digits than the spread supports.

## 10. Reproducibility statement

A short paragraph stating: code and data availability, the seeds and number of
runs, the hardware and software environment, the tuning budget, and where the
numbers in each table come from. Venue checklists often require this; the
venue's wording governs (see `venue-compliance`).
