# Comparison and analysis

## Table of contents

1. Locate the results
2. Build the comparison table
3. Statistical reading
4. Turn data into findings
5. Output

## 1. Locate the results

Find every relevant result file (JSON, CSV, tracker or log tables) under the places the project uses for
outputs, for example `results/`, `outputs/`, `logs/`, `figures/`. Parse them into structured rows. Note which
files were not found or not parsable; do not guess missing values.

## 2. Build the comparison table

Organize by:

- **Independent variables**: model or method, hyperparameters, data configuration.
- **Dependent variables**: the primary metric (accuracy, loss, perplexity, F1, ...) and secondary metrics.
- **Delta versus baseline**: always compute the relative improvement and the absolute difference, and name the
  baseline and whether it was reproduced here or quoted from a paper.

Keep failed and diverged runs in the table, marked, instead of dropping them.

## 3. Statistical reading

- Several seeds: report the mean, the spread (state whether it is standard deviation or standard error),
  and the number of seeds; check that reruns agree.
- A parameter sweep: say whether the trend is monotonic, U-shaped or plateaus.
- Flag outliers and suspicious runs and route them to `safe-debug` (abnormal result mode) instead of removing them.
- A difference smaller than the seed-to-seed spread is not an improvement. For tests, intervals and
  multiple comparisons use `stats-audit`.

## 4. Turn data into findings

For each finding write four lines:

1. **Observation**: what the data shows, with numbers and where they are.
2. **Interpretation**: why it might be happening. Label it a hypothesis.
3. **Implication**: what it means for the research question.
4. **Next step**: the experiment that would test the interpretation (`experiment-plan` designs it).

If a finding is significant, draft a concise one- or two-sentence finding statement and propose where in the
project notes it goes; the author makes the edit.

## 5. Output

Always include: the raw data table, numbered key findings, and suggested next experiments if any.
