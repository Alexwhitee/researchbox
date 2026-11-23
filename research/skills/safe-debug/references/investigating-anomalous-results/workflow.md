# Investigating Anomalous Results

Resolve scripts, manifests and references from the directory containing this workflow unless a path explicitly names another skill.

## Contents

- [Overview](#overview)
- [The Iron Law](#the-iron-law)
- [When to use](#when-to-use)
- [When NOT to use](#when-not-to-use)
- [The four phases](#the-four-phases)
- [Red flags: stop and investigate](#red-flags-stop-and-investigate)
- [Signals from the author that something is wrong](#signals-from-the-author-that-something-is-wrong)
- [Common rationalizations](#common-rationalizations)
- [Output](#output)
- [Boundaries](#boundaries)

## Overview

Random tweaks waste time and manufacture false findings. Quietly dropping the inconvenient data point, nudging a
cutoff or re-running until it works does not fix the problem; it fabricates a result.

**Core principle:** always find the root cause before adjusting anything. An adjustment made before the cause is
understood is, at best, noise and, at worst, fraud. Violating the letter of this process is violating its spirit.

The first question for any anomaly: is this a code bug, a data issue, or a real finding? A real finding is not
something to fix.

## The Iron Law

```
NO ADJUSTMENTS WITHOUT ROOT-CAUSE INVESTIGATION FIRST
```

No dropping data, changing a test, transforming a variable, re-running with new parameters or "cleaning" until
Phase 1 is complete.

## When to use

- A result is surprising, too good, or contradicts what is known.
- An impossible value appears (negative count, probability above 1, age of 500).
- A pipeline errors or a model won't converge.
- A result contradicts a sanity check or a simple cross-tab.
- A replication or robustness check disagrees with the primary result.
- Performance is suspiciously high (often leakage).

Use it especially when the anomaly is **convenient** (it supports the hypothesis), under time pressure, and
after one quick adjustment has already been tried.

## When NOT to use

- A plain traceback, CUDA out-of-memory, shape mismatch or checkpoint load failure in a research repository:
  `safe-debug` reads and fixes it conservatively. Come back here when the symptom is a wrong number rather
  than a crash.
- A normal result that just needs checking before it is claimed: `result-audit`.
- A complete evaluation audit (fake reference data, self-normalized scores, scope): `result-audit`.

## The four phases

Complete each before the next.

### Phase 1: Characterize the anomaly

1. **Read the output or error carefully.** The exact value, the exact message, the stack trace. Note shapes, counts
   and where in the pipeline it appears.
2. **Reproduce it deterministically.** Fixed seed, same data version. Does it happen every time? If not
   reproducible, gather more data; do not guess.
3. **Check recent changes.** What changed in the code, data version or environment since it last looked right?
   Use `git diff`, data provenance, package versions.
4. **Gather evidence at each pipeline stage.** Instrument raw, cleaned, derived and result. Print shapes, ranges,
   null counts and key summaries at each boundary to see where the anomaly enters. For example:
   `raw N=10342 mean=0.31` then `cleaned N=10298 mean=0.31 (44 dropped, expected)` then
   `derived feature mean=4e7 (WRONG: unit blew up here)` then `result: coefficient enormous (symptom; the cause is upstream)`.
5. **Classify the cause with evidence:** code bug, data issue or real finding. Do not proceed assuming one
   without evidence. `scripts/stage_probe.py` prints the boundary summaries for CSV files.

### Phase 2: Pattern analysis

1. **Find a working comparison**: a subset, variable, site or period that behaves as expected. What differs?
2. **Compare against a reference**: a known correct result, a textbook expectation, a prior estimate. Read the
   reference method completely.
3. **List every difference** between working and anomalous, however small. Do not assume "that cannot matter".

### Phase 3: Hypothesis and test

1. **One hypothesis**: "the anomaly is caused by X because Y." Write it down, specifically.
2. **Test minimally** on the smallest slice that exhibits it, one variable at a time.
3. **Verify before continuing.** Confirmed leads to Phase 4; not confirmed leads to a new hypothesis. Do not
   stack adjustments.
4. **When you do not know, say so**, then investigate or ask.

### Phase 4: Resolution

- **Code bug:** write a minimal failing check that reproduces it, fix the code at the source (not a downstream
  patch), re-run the affected steps, confirm the anomaly is gone and other results are unchanged.
- **Data issue:** handle it by a documented rule. If the rule was not fixed before the analysis, the decision is
  a deviation: record it, and the affected analysis becomes exploratory. Dropping observations is legitimate
  only when the root cause shows they are invalid measurements (for example a sensor error) and that
  justification is documented. Never drop data because it is inconvenient.
- **Real finding:** it is a result, not a defect. Do not "fix" it. If it was not what the plan expected, report
  it as exploratory and plan a fresh confirmatory test, ideally on new or held-out data, before claiming it.

If three or more adjustments fail: stop. The pipeline or the design may be wrong; repeated failures that each
reveal a new problem point to a structural issue. Discuss the design with the author before another attempt,
and record reopening the design as a deviation.

## Red flags: stop and investigate

- "Let me just drop that outlier and re-run."
- "I'll nudge the threshold until it's significant."
- "Probably a fluke, let me re-run with a different seed" (changing the seed to change the result).
- "The result I want appeared, no need to dig into why the first run didn't."
- "Quick adjustment now, understand it later."
- Proposing an adjustment before tracing where the anomaly enters the pipeline.
- An adjustment that happens to make the result support the hypothesis.

All of these mean: return to Phase 1.

## Signals from the author that something is wrong

"Is that even possible?" means a value was reported without a sanity check. "Why did that point get dropped?"
means an adjustment was not documented. "Did you check leakage?" means suspiciously good performance was not
investigated. "That seems too clean" means question the pipeline, not just the result.

## Common rationalizations

| Excuse | Reality |
|---|---|
| "It's clearly an outlier, just remove it" | "Clearly" is a guess. Find why it is extreme; document if you remove it. |
| "Re-running with a new seed fixed it" | You changed the result by chance, not the cause. |
| "The good result is the right one" | Convenient results need more scrutiny, not less. |
| "Emergency, no time to investigate" | Investigation is faster than retracting a wrong finding. |
| "Tweak the model, then understand it" | The first tweak sets a false trail. |
| "Performance is just high, ship it" | Suspiciously high performance is usually leakage. Check. |

## Output

A short investigation record: the anomaly with exact values, where it enters the pipeline (stage table), the
classification (bug, data issue, real finding) with evidence, the hypothesis tested, and the resolution taken.
Nothing in the data or code is changed until the classification is written down.

## Boundaries

- The record is kept even when the anomaly turns out to be a bug.
- Resolution of a real finding is reporting it, not repairing it.
- After resolution, verify with `result-audit`, and rerun it if the evaluation
  itself was implicated.
- Deterministic reproduction depends on fixed seeds and a pinned environment: `experiment-run` (reproducible setup mode).
