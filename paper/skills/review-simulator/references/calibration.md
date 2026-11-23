# Calibration mode

## Table of contents

1. What calibration can and cannot show
2. Inputs
3. Gold-label isolation
4. Procedure
5. Metrics to report
6. Severity grounding check
7. Reporting boundary

## 1. What calibration can and cannot show

A simulated reviewer's severity and verdict are judgements tied to criteria and one
manuscript. They are not a measured scale. Calibration mode compares the simulator against
a case where the real outcome is known, to see which way it tends to err on that kind of
paper. The result is a bounded readout about that target set, never a claim that the
simulator is calibrated in general, and it is never carried over to a different venue,
paper type, or review setup.

Ordinary reviews carry the status `NOT_CALIBRATED`. A calibration run does not change that
for later runs; it only informs how much to trust their direction.

## 2. Inputs

Ask the user for papers whose outcome is known and which they are free to share:

- Directional tier (cheap): exactly three papers, one with a minor-revision outcome, one
  with a major-revision outcome, one extreme (accept or reject). One run each.
- Fuller tier: five to twenty papers with both sides present (at least one on the accept
  or minor side, at least one on the major or reject side). Run each panel more than once
  if budget allows; take the majority verdict.

Per paper: the manuscript text, the real verdict (accept, minor revision, major revision,
reject), the venue and paper type, and optionally the real review's list of concerns.

A single known review is also usable as a quick severity check (section 4, step 4); it
gives no verdict-level signal.

## 3. Gold-label isolation

The real verdicts and real review text must not reach any reviewer seat, the setup, or the
synthesis. Fix the panel design and the criteria before opening any gold material. Join the
gold labels only after the simulated reports are frozen, and never feed the comparison
back into another run of the same attempt. If a gold label leaked into a run, discard that
run and say so.

If the manuscript is already public together with its reviews, say that the simulator may
have seen them in training; treat the result as weaker evidence.

## 4. Procedure

1. Fix the setup: venue criteria, paper type, panel size, isolation level. Same setup for
   every paper.
2. Run the simulator on each paper without gold material.
3. Freeze the reports and the derived verdict (journal mode decision, or the scorecard
   band mapped to the nearest verdict).
4. Join the gold labels. For each paper record the direction: `lenient` (simulated side is
   better than real), `exact`, or `harsh`.
5. When a real review's concerns are available, align them with the ledger: matched,
   missed by the simulator, and extra in the simulator. For each matched pair compare
   severity (blocking, major, minor).
6. Tabulate and report with the target-set size beside every number.

## 5. Metrics to report

Map accept and minor revision to the acceptable side and major revision and reject to the
reject side.

| Metric | Meaning |
|---|---|
| Direction counts | how many papers came out lenient, exact, harsh |
| Over-harsh rate | acceptable-side papers judged on the reject side |
| Too-lenient rate | reject-side papers judged on the acceptable side |
| Exact agreement | four-label matches, as a count over N |
| Boundary table | gold minor vs gold major against the simulated side, as raw counts; if one side is absent, write `not estimable` |
| Concern recall and extras | share of real concerns the ledger found; count of simulator-only concerns, split into plausible and unsupported |
| Severity agreement | for matched concerns, how often severity matched, was too high, or too low |

With fewer than about ten papers say that rates are unstable and show raw counts instead
of percentages. Do not report an AUC, a ranking of papers, or an average of verdict labels:
the four labels are not an interval scale. Do not claim stability, because the run did not
test it.

## 6. Severity grounding check

For every major or blocking concern in the simulated ledger, classify how well its
severity is grounded:

| Class | When |
|---|---|
| high risk | severity depends on a field norm or a core-result boundary, and no applicable external grounding was supplied |
| medium risk | a possible standard was named but its applicability was not shown |
| low risk | severity does not rest on a field norm, or the norm is grounded in a checkable source |

Judge whether grounding was supplied, not whether the norm is true by your own memory. Report
raw counts. A high count means the simulator tends to apply generic standards from other
subfields; the practical response is to lower those concerns to minor until grounded.

## 7. Reporting boundary

Say in the report: which target set, how many papers, the setup, that gold labels were
isolated until freeze, and that the readout is directional and bounded. Offer one practical
adjustment for later runs, such as "treat blocking claims about statistics with extra
suspicion for this paper type", only when the counts support it. Never write that the
simulator is "calibrated", "validated", or "accurate" without those limits.
