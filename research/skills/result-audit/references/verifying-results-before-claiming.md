# Verifying Results Before Claiming

> Merged skill. This file was the `SKILL.md` of `verifying-results-before-claiming` before it was merged into `result-audit`.
> Paths such as scripts/, references/ and assets/ are relative to the `result-audit` skill root.
> Original trigger: Gate that stops any result, effect, significance or reproducibility claim until the analysis has been run fresh from raw data and its actual output read. Use when about to report, write up or commit a finding, to say "it reproduces", "it's significant", "there is no effect", "the assumptions hold", or when a subagent reports success. Triggers: 声称结果前, 先重跑再下结论, 重跑结果一致吗, evidence before claims.

## Contents

- Overview
- The Iron Law
- When to use
- When NOT to use
- The gate function
- Common failures
- Red flags: stop
- Rationalization prevention
- Key patterns
- Output
- Boundaries


## Overview

Claiming a finding without fresh verification is dishonesty, not efficiency.

**Core principle:** evidence before claims, always. Violating the letter of this rule is violating its spirit.

## The Iron Law

```
NO CLAIMS WITHOUT FRESH REPRODUCED EVIDENCE
```

If the analysis has not been run in the current state and its actual output read, its result cannot be
claimed. "It was significant earlier" is not evidence now.

## When to use

Always before: stating a result, effect or significance; saying an analysis reproduces or that assumptions hold;
expressing satisfaction about a finding; writing up, reporting or committing a conclusion; requesting review;
trusting a subagent's output.

## When NOT to use

- The result is surprising, impossible, or a pipeline failed: stop and use `safe-debug` (abnormal result mode)
  first, then come back here to verify the resolution.
- Judging which claims a verified set of results supports: `result-to-claim`.
- Checking that an evaluation is honest and fair: the audit procedure in `SKILL.md`.
- Setting up the environment so a rerun is possible: `experiment-run` (reproducible setup mode).
- Reporting rules for tests and intervals: `stats-audit`.

## The gate function

Before claiming any result or expressing satisfaction:

1. **Identify**: what command or analysis proves this claim?
2. **Run**: execute it fresh and complete, from the immutable raw data, with the fixed seed.
3. **Read**: the actual output: the estimate, the interval, the p-value, the diagnostics.
4. **Check**: do the method's assumptions hold, and does it reproduce? For a claim called confirmatory, check
   that the analysis plan was fixed before the data were seen and that the frozen plan has not been edited
   since (compare the frozen and current versions; commit order alone does not prove it).
5. **Verify**: does the output support the claim? If not, state the real result with the evidence. If yes, state
   the claim with the evidence (number and interval).
6. **Only then** make the claim.

Skipping any step is asserting, not verifying.

## Common failures

| Claim | Requires | Not sufficient |
|---|---|---|
| "The effect is significant" | fresh run; read estimate, interval and p | "it was significant before" |
| "There is no effect" | effect size and an interval showing precision | a non-significant p (may be underpowered) |
| "The result reproduces" | re-run from raw data with fixed seed gives the same number | "it ran fine earlier" |
| "Assumptions are met" | the diagnostic output, read | "it's probably fine" |
| "The model is good" | out-of-sample metric | in-sample fit or training accuracy |
| "Data cleaned correctly" | validation counts (rows in and out, ranges) | "the script ran without error" |
| "Confirmatory finding" | the frozen plan is unedited and the analysis re-run as registered | the plan file was committed before the results |
| "The subagent finished" | inspect the committed artifacts and the diff | the subagent said "done" |

## Red flags: stop

- Words like "should", "probably", "seems to", "looks significant".
- Satisfaction before verification ("Great, it worked!", "Confirmed!").
- About to write up, report or commit a conclusion without a fresh run.
- Reporting a p-value computed before the latest code change.
- Calling a result reproducible without re-running it from raw.
- Trusting a subagent's success report.
- Describing a non-significant result as "no effect" without checking power or the interval.
- Any wording that implies a finding without having just produced the evidence.

## Rationalization prevention

| Excuse | Reality |
|---|---|
| "It was significant last run" | Re-run it now. Code or data may have changed. |
| "I'm confident in the result" | Confidence is not evidence. |
| "The script ran without errors" | Running is not correct. Read the output. |
| "p < .05, so it's real" | p is not the probability the effect is real. Report effect and interval. |
| "p > .05, so no effect" | Could be underpowered. Absence of evidence is not evidence of absence. |
| "The subagent reported success" | Verify the artifacts independently. |
| "It reproduces, I'm sure" | Re-run from raw with the seed and show the same number. |
| "Different words, so the rule doesn't apply" | Spirit over letter. |

## Key patterns

- Significance: re-run the model, read `beta=0.23, 95% CI [0.08, 0.38], p=.002`, then say "exposure raises the
  outcome; the interval excludes zero". Not: "the effect looked significant".
- Reproducibility: fresh environment, re-run from raw with the seed, same estimate to reported precision, then
  "reproduces". Not: "it ran earlier".
- Null result: read `beta=0.01, 95% CI [-0.12, 0.14]`, then "no detectable effect; the interval rules out effects
  larger than about 0.14". Not: "p=0.3, so there is no effect".
- Model performance: held-out test set used once, `AUC=0.78`, then "out-of-sample AUC 0.78". Not: "training
  accuracy is 0.97, the model is great".
- Delegation: a subagent reports done, inspect the code and output artifact, then report the actual state.

## Output

The claim, stated with its number and interval and the command and seed that produced it; or the real result when it
does not support the claim.

## Boundaries

Run it fresh. Read the output. Check it reproduces. Then state the result with the number and the interval. A
confirmatory label needs the frozen plan to be intact; otherwise report the finding as exploratory.
