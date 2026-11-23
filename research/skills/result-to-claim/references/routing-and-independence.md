# Routing and independence

## Table of contents

1. Routing after the verdict
2. Independent reader
3. Fail closed
4. Recording

## 1. Routing after the verdict

**`no`.** Record in the project notes what was tested, what failed, hypotheses for why, and constraints for
future attempts (what not to try again). Decide with the author whether to pivot to another idea or try a
different approach. If the result was unexpected rather than simply weak, run `safe-debug` (abnormal result mode)
before concluding anything about the idea.

**`partial`.** Update the working claim to what is supported and record the gap. Design the supplement with
`experiment-plan`, run it with `experiment-run`, audit it with `result-audit`, then rerun this gate. If the
same claim comes back `partial` more than once, record the analysis and consider narrowing the claim or
switching ideas instead of adding runs indefinitely.

**`yes`.** Record the confirmed claim. If ablations are incomplete, hand off to `experiment-plan` in ablation
mode. If the evidence is complete, writing can start (`paper-writer`), and the
statistical reporting can be checked with `stats-audit`. Before submission, compare against venue
expectations with `experiment-plan` (venue evidence mode).

## 2. Independent reader

The strongest version of this gate has a second reader who sees the claim, the experiment list and the raw
results, forms its own judgment and answers the same fields. The executor passes paths and the claim, never
its own interpretation of why results look good. See the same rules as in the independent-reader protocol of
`result-audit` (what may and may not be passed). A second reader may be a different model family, a fresh
session without the executor's notes, or a human collaborator; no particular service is required.

## 3. Fail closed

If an independent reader was requested and cannot answer, write a ledger whose verdicts are all
`REVIEW_UNAVAILABLE` and stop; do not fill in your own verdicts in its place, and do not let downstream steps
(ablation planning, paper claims) consume the run as if judged. The deterministic pre-check may still reject a
claim as `no` with `evidence_not_found`, because a missing number needs no reviewer. Only a supportive or
ambiguous outcome requires one.

If no independent reader was requested, a separate fresh pass is acceptable and must be disclosed in the report.

## 4. Recording

Whatever the verdict, write the result and reasoning into the project notes (a findings file or equivalent),
and keep the ledger next to the results it points to. A repeated gate run changes nothing unless results
changed: do not rerun it on a timer or in a loop that stops when it passes.
