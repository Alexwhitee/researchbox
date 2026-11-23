# Templates

## Table of contents

1. Information to extract
2. Statistical analysis paragraph
3. Reproducibility statement skeleton
4. Results wording
5. Missing-information labels
6. Replying to a statistical reviewer comment
7. Final QA

## 1. Information to extract

For every major analysis: endpoint or metric; groups or systems; independent
unit; independent replicates and sub-measurements; pairing, blocking or
nesting; inclusion and exclusion rules; missing-data handling; randomisation
and blinding if any; transformation; test or model; assumptions or the
rationale for a robust method; multiplicity handling; estimate, uncertainty
and sample size; software, packages and versions; seeds and tuning protocol
for learning systems.

## 2. Statistical analysis paragraph

Order that reads cleanly:

1. Software and environment.
2. Summary convention (mean with SD, median with IQR, and so on).
3. Definition of `n` for each experiment class.
4. Tests or models for each comparison, paired or unpaired.
5. Multiplicity strategy: the family and the correction, or the prespecified
   primary comparison.
6. Thresholds and exact reporting.
7. Exclusions and robustness.

Skeleton, usable only after the author's facts are filled in:

```text
All experiments were run with AUTHOR_INPUT_NEEDED independent seeds per
method, varying AUTHOR_INPUT_NEEDED (initialisation, data order, augmentation).
Values are given as mean ± AUTHOR_INPUT_NEEDED (SD | SE | 95% CI) over runs.
Hyperparameters and checkpoints were selected on the validation set; the test
set was evaluated once per final configuration. All methods received the same
tuning budget of AUTHOR_INPUT_NEEDED trials. Differences between methods were
assessed with AUTHOR_INPUT_NEEDED (paired bootstrap over test items, with
AUTHOR_INPUT_NEEDED resamples | paired test over runs), and p values were
corrected across AUTHOR_INPUT_NEEDED comparisons using AUTHOR_INPUT_NEEDED.
Runs that failed to converge were AUTHOR_INPUT_NEEDED. Analyses used
AUTHOR_INPUT_NEEDED.
```

For experimental sciences, replace the run language with the independent unit
(animal, culture, donor, batch), state that technical replicates were averaged
before inference, and describe the test, correction and exact reporting.

## 3. Reproducibility statement skeleton

```text
Code and data: AUTHOR_INPUT_NEEDED. Seeds and runs: AUTHOR_INPUT_NEEDED.
Compute: AUTHOR_INPUT_NEEDED (hardware, total GPU hours). Software:
AUTHOR_INPUT_NEEDED (versions). Source of numbers: Table AUTHOR_INPUT_NEEDED
from our runs; Table AUTHOR_INPUT_NEEDED from the cited papers under the
protocols they describe.
```

## 4. Results wording

Prefer:

- "Method A exceeded Method B by X points (95% CI Y to Z, paired bootstrap over
  N items, S seeds)."
- "The difference is within the seed-to-seed spread (SD = X), so the data do not
  separate the methods."
- "The independent unit was the training run; per-item results are shown to
  illustrate within-run spread."
- "The evidence is consistent with an improvement, although the small number of
  runs limits precision."

Avoid: "proves", "conclusively", "highly significant" with no effect size, "no
difference" from a non-significant result, `n = 5000` when there were three
runs, and a table that bolds one method when others are inside the noise.

## 5. Missing-information labels

Short and factual, one question each:

- `AUTHOR_INPUT_NEEDED: how many seeds per method, and what do they vary?`
- `AUTHOR_INPUT_NEEDED: what does the error bar in Fig. 3 represent?`
- `AUTHOR_INPUT_NEEDED: was the test set used for any selection?`
- `AUTHOR_INPUT_NEEDED: tuning budget for each baseline.`
- `AUTHOR_INPUT_NEEDED: were comparisons corrected for multiple testing?`
- `AUTHOR_INPUT_NEEDED: software and version.`

## 6. Replying to a statistical reviewer comment

```text
Reviewer concern
- <quote or short paraphrase>

Author-side action
- <analysis, text or figure change; new runs needed or not>

Draft response
- We thank the reviewer. We now report AUTHOR_INPUT_NEEDED in Section
  AUTHOR_INPUT_NEEDED and Table AUTHOR_INPUT_NEEDED. The revised text states
  "AUTHOR_INPUT_NEEDED".

Manuscript change
- Location: <section, figure, table>
- Replacement text: <text>
```

Do not state that a new analysis was performed unless the author supplies the
result. Route the full response letter to `rebuttal-writer`, and the
reviewer-mindset strategy to `rebuttal-writer`.

## 7. Final QA

1. Is the independent unit defined, and is it what `n` counts?
2. Are independent replicates separated from sub-measurements?
3. Does every central claim map to a comparison, an estimate and an interval?
4. Is multiplicity handled or declared exploratory?
5. For learning systems: seeds, run count, tuning budget, validation versus
   test use, contamination.
6. Does any sentence say more than the evidence supports?
7. Are gaps marked, not filled with invented values?
8. Are findings neutral in tone and ranked by severity?
