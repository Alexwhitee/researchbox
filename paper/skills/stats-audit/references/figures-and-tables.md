# Figures and tables

## Table of contents

1. What every quantitative panel must state
2. Plot types
3. Significance marks
4. Source data and supplementary statistics
5. Panel audit format

Chart-type choice, colour, canvas sizing and axis honesty belong to
`presentation-pipeline` (figure design mode). This file covers only what a figure or table must state so
its statistics can be interpreted.

## 1. What every quantitative panel must state

For each panel or table, the caption or its note should say:

- what each mark, bar, box, line or shaded band represents;
- the definition of `n` and its value for that panel (independent runs, seeds,
  subjects, datasets, items);
- the summary statistic: mean with SD, mean with SE, mean with 95% CI, median
  with IQR, all points;
- how the interval was computed when it is not obvious (bootstrap over items
  or over runs, t-interval, number of resamples);
- the test or model and whether the comparison is paired;
- the correction applied when several comparisons are shown;
- the exact p value or the thresholds behind any marks;
- whether values shown are raw data or aggregated.

## 2. Plot types

| Type | Risk | Requirement |
|---|---|---|
| Bar chart | Hides `n` and the distribution | Show individual points when `n` is small; define the error bar; state `n` |
| Line with band | Band meaning unclear | Say whether the band is SD, SE, CI or min-max, and over what |
| Training curve | One run shown as the trend | Show mean over runs with the spread, or all runs; state the smoothing |
| Box plot | Convention varies | State the median line, box bounds, whisker rule, outlier rule, `n` |
| Violin or density | Dense items look like many independent experiments | Say what the points are and the independent unit |
| Scatter and regression | Fit read as causal | Give the coefficient, its uncertainty, `n`, and whether points are independent |
| Heatmap | Selection after the fact, hidden scaling | State normalisation, clustering, and multiplicity handling for highlighted cells |
| Radar | Axes scaled arbitrarily, area misread | State scaling per axis; add a table with the numbers |

## 3. Significance marks

Stars alone are insufficient. State the thresholds, the test, whether the
p values are corrected, and where exact values are available. A mark placed on
a comparison needs the same comparison in the methods. `ns` should not be read
as "no effect"; give the interval or the exact p value. Do not mark
significance on a comparison that was not planned without saying so.

## 4. Source data and supplementary statistics

State whether the underlying per-run or per-item values are available (a table
in the appendix, a data file, or code that regenerates the figure). Per-run
results for the main table belong in the appendix when they do not fit in the
body. Record the number of runs and seeds there.

## 5. Panel audit format

```text
Figure or table: <id>
Current statement: <what the caption says about n, spread, test>
Problem: <what is missing or ambiguous>
Risk: <what a reader or reviewer will conclude>
Fix: <required statement>
Suggested caption text: <ready to paste; blanks as AUTHOR_INPUT_NEEDED>
```

Caption sentence skeleton:

```text
Points show <AUTHOR_INPUT_NEEDED> across <n = AUTHOR_INPUT_NEEDED independent
runs with different seeds>. Bars show mean and <SD | SE | 95% CI computed by
AUTHOR_INPUT_NEEDED>. Marks indicate <test, correction> p values:
* p < 0.05, ** p < 0.01. Exact values are in Table AUTHOR_INPUT_NEEDED.
```
