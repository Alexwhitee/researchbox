---
name: result-to-claim
description: >-
  Decides what a finished set of experiments actually supports: for each intended claim it
  records yes, partial or no with an evidence pointer into the raw output, what the data does
  not support, which evidence is missing, how the claim should be reworded, and the next step.
  Rejects verdicts without evidence. Use when experiments have completed and before writing the
  paper, running ablations or replying to reviewers, or when the user says 结果能支撑什么结论,
  claim 够不够, does this support the claim, is this claim allowed.
metadata:
  stage: audit
---

# Result-to-Claim

## Overview

Experiments produce numbers; this gate decides what those numbers **mean**. It takes the results and the
claims they were meant to test and returns, per claim, a verdict (`yes`, `partial`, `no`) tied to evidence you
can open, the part the data does not support, the evidence still missing, a suggested rewording, and where
to go next. The bundled script keeps the ledger honest: no verdict without a pointer to raw output.

The judgment is made from raw evidence and the claim, not from the executor's account of why the results
are good. A claim is never rounded up: `partial` stays `partial`.

## When to use

- A set of experiments finished (main results, not sanity checks) and claims are about to be written.
- Results are ambiguous and an objective read is needed before committing.
- Before ablations: the ablation plan should target what the verdict says is still open.
- Before answering a reviewer's "is this claim supported" with new text.

## When NOT to use

- Checking that the results themselves are real, fair and honestly evaluated: `result-audit` (run it first;
  this gate consumes its integrity status).
- A result that is surprising or impossible: `safe-debug` (abnormal result mode) before any verdict.
- Whether the manuscript's wording and abstract match results already written: `integrity-audit`.
- What a given venue expects to see: `experiment-plan` (venue evidence mode).
- Designing the experiments that fill a gap: `experiment-plan`.
- Reporting statistics in the paper: `stats-audit`.

## Core procedure

For managed projects, prepare the ledger for the workflow analysis event. Preserve contrary runs and give a narrower revision for partial or proxy evidence. Record the basis and limitations of manual independence checks. Use the resulting live `evidence_scope` to identify the final ceiling for each claim.

For a managed project, run validation with `--precise`. Point at a numeric leaf such as `results/main.json#em.R` or an eligible comparison metric. Verify method, unit and actual seed coverage. Return the ledger and audit to `experiment-pipeline` for one G4 decision across primary claims. The per-claim routing below supplies recommendations only.

1. **Collect results and claims.** The intended claims (from the research proposal, plan or notes), the
   experiments run (method, dataset, config), main metrics with baseline deltas, which experiments are done
   versus still running, known caveats, and where raw outputs live (result files, logs, a tracking service
   export if one is used). Do not paraphrase results; keep pointers.
2. **Fill the ledger.** One row per claim in `assets/claim-ledger.template.csv`. Columns include the claim,
   its scope as worded (datasets, seeds, settings), the cited number and where it is, the verdict, the
   confidence, the evidence pointer and the integrity status. See: references/ledger-and-verdicts.md
3. **Deterministic pre-check.** `python scripts/claim_ledger.py validate LEDGER.csv --root RESULTS_DIR` checks
   that every pointer exists, that cited values occur in the pointed file, that `yes` and `partial` rows are
   not unbacked, that confidence and integrity status are consistent with the verdict, and that wording
   does not outrun scope. A claim whose number is not in its file is `no` with `evidence_not_found`; it is not
   argued for. A passing check means the evidence **exists**; whether it **supports** is the next step.
4. **Judge.** For each claim that survives, answer in the ledger fields: what the results support, what they do
   not, the missing evidence, a suggested revision (strengthen, weaken or reframe), the next experiments, and
   the confidence. A single positive result on one dataset does not support a general claim. Low confidence
   means treat the verdict as inconclusive and add evidence rather than commit.
5. **Apply the integrity status.** If a `result-audit` report exists, carry its status into the row. `fail`
   forces low confidence and the label `[INTEGRITY CONCERN]`; `warn` adds `[INTEGRITY: WARN]`; no audit means
   the verdict is labelled `provisional, no integrity audit`.
6. **Second reader (optional).** The verdict is stronger if a different model or person judges from the raw
   files without your framing. If none is available, do a separate fresh pass, and say so in the report.
   If a requested independent reader fails to answer, write `REVIEW_UNAVAILABLE` and stop; do not
   substitute your own verdict for it. See: references/routing-and-independence.md
7. **Route.** `no`: record what was tested, why it likely failed, constraints for future attempts, and decide
   with the author whether to pivot. `partial`: narrow the working claim to what is supported, design
   the supplement (`experiment-plan`), rerun this gate after. `yes`: record the claim; if ablations are
   missing go to `experiment-plan` in ablation mode; if evidence is complete, writing can start
   (`paper-writer`) and venue gaps can be checked (`experiment-plan` (venue evidence mode)).

## Output

For a managed ResearchBox project, use the registered ledger path when revising results. For a new
ledger, use the host-provided path from `workflow.py layout-check` and resolve evidence pointers from
the project root.

For the optional paired-comparison audit from `result-audit`, cite its JSON report and the exact metric key in the existing evidence pointer. Validate the ledger with the same evidence root used for the audit. The validator checks formal eligibility, matching claim and metric, and current hashes of the cited inputs. Apply the normal scientific judgment before marking a claim supported.

When a claim is narrowed or withdrawn, keep a dated or committed copy of the prior ledger, update the current row, and append a correction to the project's `PIPELINE.md` with the claim ID, old and new wording, reason and raw evidence. Give writing and presentation reviewers the change and its affected locations. Use the existing sentence-to-claim map for manuscripts and claim IDs in figure captions, slide notes or their source list for visuals. List unlinked result statements for manual review. Recheck the revised manuscript with the existing ledger gate and link checks.

The completed ledger, a short verdict summary per claim (verdict, confidence, one line each for supported and
unsupported parts, missing evidence, next step), the integrity tags, and the routing decision. Findings are
written to the project notes whatever the verdict, so a failed claim is on record.

## Boundaries

- No `yes` or `partial` without an evidence pointer into raw output that was actually read.
- Never round `partial` up to `yes`; never leave a failed claim unrecorded.
- A negative or null result is a result: record it and its scope, do not tune until the claim passes.
- The script is a lexical aid. It cannot judge scientific support; that stays with the reviewer and the author.
- The author owns the claims. This gate recommends the wording and the evidence to add.
- Keep the `claim_id` of the plan or paper contract (`C1`, `C2`) and never renumber: the writing chain keys
  on it. A validated ledger is the hand-off to writing and is read-only for the writers; a manuscript
  sentence may not claim more than its row's verdict (`yes` full, `partial` only the narrower `revision`
  wording, `no` nothing). If a verdict changes, rerun the experiments and update the ledger here.
