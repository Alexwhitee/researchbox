# Experiment triage

## Table of contents

1. Purpose
2. Classes
3. Questions to ask per candidate
4. Common request patterns
5. Negative-result handling
6. Reporting rules
7. Output table

## 1. Purpose

Reviewers ask for more experiments than any window allows. Triage decides which
to run, which to answer with existing evidence, and which to decline with a
scientific reason. Generate candidates only from actual reviewer requests.

## 2. Classes

| Class | Meaning | Action |
|---|---|---|
| `must_do` | Answers a P0 concern, feasible in the window, result explainable in the space available | Run first |
| `high_value_optional` | Raises credibility on a P1 concern | Run if time remains |
| `nice_to_have` | Weak decision impact or too costly in space | Usually skip |
| `not_recommended` | Too costly, not permitted, weakly linked, or likely to raise more questions than it settles | Do not run; use the fallback |
| `needs_user_decision` | Depends on compute, data access, or risk tolerance only the author knows | Ask once, with a recommendation |

## 3. Questions to ask per candidate

1. Which reviewer and which ledger row asked for it?
2. Can the existing paper, appendix, or logs already answer it? A paper-only
   lookup is often the best "experiment".
3. What is the smallest run that answers the exact question?
4. Does it fit the compute and time? Give a rough estimate and label it one.
5. If the result is negative or mixed, does the response survive? State the
   fallback before running.
6. Does the venue allow new results at this stage, and in what form?
7. How much of the response space would reporting it take?

## 4. Common request patterns

Missing or closest baseline; ablation of a claimed component; sensitivity or
hyperparameter analysis; variance, repeated seeds, or confidence intervals;
robustness on another split, domain, or dataset; efficiency (runtime, memory,
parameters); failure-case analysis; reproducibility details (configs, seeds,
preprocessing); human evaluation only if already available or truly feasible.

Fairness check for baseline requests: run the baseline under the protocol the
paper uses, or state the protocol difference openly. A baseline run under a
weaker setting than the proposed method is not evidence.

## 5. Negative-result handling

Decide before running what happens if the number is bad:

- Report it honestly and narrow the claim, when the result is informative.
- Leave it out of the response only if it is not needed to answer the concern
  and omitting it does not mislead. Never report a favorable subset while
  hiding the unfavorable rest of the same experiment.
- Move the finding into the limitations discussion of the revised manuscript.

## 6. Reporting rules

- A result is reported only when an output file or log exists.
- Report the exact setting: data split, seeds, metric, and any difference from
  the main experiments.
- State what the result shows and what it does not show.
- If a run is still in progress at the deadline, say so or omit it. Never write
  it as complete.
- Every reported number goes on the author sign-off list.

## 7. Output table

| ID | Class | Ledger rows | Smallest run | Time and compute estimate | Risk if negative | Fallback if skipped | Venue permits | Author decision | State |
|---|---|---|---|---|---|---|---|---|---|
| EXP-001 | must_do | R2.W1 | Baseline X under paper protocol | about 6 GPU hours (estimate) | low | clarify protocol, cite Table 2 | yes | accepted | not_started |

State values: `not_started`, `running`, `done`, `abandoned`.
