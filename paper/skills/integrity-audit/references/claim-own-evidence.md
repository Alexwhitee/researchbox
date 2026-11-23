# Claim to the author's own evidence

## Table of contents

1. Why a separate check
2. Result claims against artifacts
3. Drift across sections
4. The strength ladder
5. Mechanical aids
6. Ledger use

## 1. Why a separate check

A source-alignment check cannot catch a number the author never measured. Claims
about the author's own experiments have no external document to read, so the
evidence is the author's tables, logs, configs and scripts. These claims are
where fabricated or mis-copied numbers hide, and where narrative drift happens
after revisions.

## 2. Result claims against artifacts

For every numeric or comparative result claim, get the artifact it came from:

- the table or figure number, and the file or log behind it;
- how the number was computed (mean over which runs, which split, which metric);
- the run count: does "5 seeds" match five run directories or log entries?

Record `read_scope: own-results` and put the artifact in `evidence_pointer`
(`results/main.csv row 4`, `Table 2`) and the matching line in `evidence_quote`.
If the author cannot point to an artifact, the verdict is `cannot-check` with the
note "no artifact supplied". Say so plainly; do not infer from plausibility.

## 3. Drift across sections

Compare the abstract, introduction contributions, experiments, and conclusion for
each result:

- a number in the abstract that appears nowhere in the body, or differs
  (41.7 in the abstract, 18.3 in the results);
- a contribution listed in the introduction with no experiment behind it;
- a conclusion stronger than the evidence ("always", "eliminates", "solves");
- a limitation present in the results but absent from the abstract;
- datasets, baselines, or settings named differently across sections.

Report the pair of locations and the smaller claim the evidence supports.

## 4. The strength ladder

Rank claim verbs and keep wording at or below what the evidence earns:

`observed` < `is associated with` < `suggests` < `indicates` < `shows` <
`demonstrates` < `establishes` < `proves`. Causal wording ("causes", "drives",
"leads to") needs an intervention or a controlled comparison, not a correlation.
Universal wording ("always", "all", "never") needs evidence over the whole domain
named, otherwise restrict it to the tested range.

Novelty and priority words ("first", "novel", "state of the art") need a stated
comparison set and date. If none is given, flag and propose bounded wording
("to our knowledge, among the methods we compared").

## 5. Mechanical aids

- `python scripts/integrity_tools.py numbers paper.tex` lists numbers in the
  abstract, introduction and conclusion with no counterpart in other sections.
  Rounding and unit changes appear as findings; judge them by hand.
- `python scripts/integrity_tools.py extract paper.tex` marks strength words and
  causal verbs in the `kind` column.

These are lexical. A clean result means no mismatch was detectable by those
patterns, not that the numbers are right.

## 6. Ledger use

Add one row per result claim. For drift, add the abstract-level claim as the row
and describe the mismatch in `notes` with both line numbers. Verdicts follow the
same rules: `supported` needs pointer and quote, `partial` or `unsupported` needs
notes naming what is missing.

When a claim ledger from `result-to-claim` exists, link each `own-results` row to its research claim in a
two-column table: the manuscript row id (`C003`, numbered by `extract`) and the research claim id (`C1`, from the
plan or contract). These are two different id spaces; never reuse one for the other. The ledger verdict is a
ceiling: a sentence may be `supported` only under a `yes` row, at most `partial` under a `partial` row, and
`unsupported` or `cannot-check` under a `no` row or a row whose integrity status is `fail`.
