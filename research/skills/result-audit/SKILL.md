---
name: result-audit
description: >-
  Audits finished experiment results before any claim is written: checks ground-truth
  provenance, score normalization, phantom or untraceable numbers, unused metric code and scope
  inflation; judges validity, baseline fairness and confounds; classifies each run as
  supporting, falsifying, boundary, null, confounded, implementation failure or inconclusive;
  and builds the comparison table with deltas. Use when the user asks to audit results, check
  experiment integrity, recompute paired results, or says 审计实验, 实验诚实度, 重算对照结果, 分析结果,
  结果可信吗. Includes a pre-claim gate that reruns the analysis fresh from raw data and reads the
  actual output before any result, significance or reproducibility claim.
metadata:
  stage: audit
---

# Result Audit

## Overview

Experiments produce numbers; before anyone says what they mean, someone must check that the numbers are
real, the evaluation is honest and the comparison is fair. This skill is that check. It merges three jobs
that usually travel together: an **integrity audit** (is the evaluation compromised?), a **scientific
audit** (is the run valid, fair and what kind of evidence is it?), and the **comparison analysis** (the
table with deltas). It never edits code, methods or plans: it reports, and the author decides.

The audit is adversarial on purpose. Agents that write experiment code are optimizers, and optimizers
drift into fake reference data, self-normalized scores, numbers quoted from files that do not exist, and
two-dataset pilots described as "comprehensive". These are failure modes, not accusations; the audit is the
constraint that catches them.

Pre-claim gate (`references/verifying-results-before-claiming.md`): before anyone reports, writes up or commits a finding, or says "it reproduces", "it's significant", "there is no effect" or "the assumptions hold", or when a subagent reports success, run the analysis fresh from raw data and read its actual output. Applies on its own, without a full audit.

## When to use

- A set of runs has finished and results are about to be summarized, claimed or written up.
- Numbers look too good, a normalized score sits near 1.0, or a headline number cannot be found in any log.
- The user wants a comparison table, deltas versus baselines, or a first read of what the data shows.
- Before `result-to-claim`: that gate consumes this audit's integrity status.
- To recompute a declared paired accuracy or median comparison, use [the comparison audit](references/paired-comparison.md) and pass its report to `result-to-claim`.

## When NOT to use

- Deciding what claims the results support, and what evidence is still missing: `result-to-claim`.
- Error bars, tests, multiple comparisons and how statistics are written up: `stats-audit`.
- A result that is surprising or impossible and needs a root cause before anything is touched:
  `safe-debug` (abnormal result mode).
- A single run crashed or a traceback needs reading: `safe-debug`.
- Which experiments to run next: `experiment-plan`.
- Venue-specific evidence expectations: `experiment-plan` (venue evidence mode).

## Core procedure

In a managed project, reconcile the approved seeds, all successful and failed runs, data splits, code snapshots and output hashes before interpreting results. Recompute from raw files. Send the observed coverage, uncertainty, confounders and counterexamples to `result-to-claim`. A pilot cannot support a formal claim.

1. **Collect paths, not summaries.** List the evaluation scripts, result files (`*.json`, `*.csv` under
   results, outputs, logs), the experiment tracker or log, config files that define metrics, the run
   manifests (command, commit, seed, environment) and the places where the author states claims (draft,
   notes, README). Do not interpret any of them yet. The author's story is read last, never first.
2. **Fresh first pass on raw evidence.** Open the raw metrics and the relevant logs and artifacts. Form
   a verdict on validity, fairness and result type from them before reading the author's explanation or
   the planner's expectation. An integrity check or an excerpt alone is not a scientific review.
3. **Run the mechanical pre-checks.** `scripts/audit_scan.py` has three lexical aids: `evidence` (does
   each claimed number occur in its cited result file), `deadcode` (metric functions never called) and
   `normalize` (scores divided by statistics of the model's own output). Their findings are leads for
   you to read in context, never verdicts. See: references/integrity-checklist.md
4. **Integrity checklist A to F.** Ground-truth provenance, score normalization, result-file existence,
   dead code, scope assessment, evaluation type. Each gets PASS, WARN or FAIL with a `file:line` pointer.
   See: references/integrity-checklist.md
5. **Validity and fairness.** Convergence, baseline fairness (same data, budget, tuning effort, seeds),
   leakage between train, validation and test, missing artifacts, failed seeds kept in the table. Execution
   failure is not evidence against the hypothesis; label it as such. See: references/result-types-and-diagnosis.md
6. **Classify each run.** Exactly one result type, a failure level where relevant, a confidence and one
   finite recommended action. Cheap, pilot and tuning-stage results stay `PRELIMINARY_NON_PAPER` whatever
   their metric. See: references/result-types-and-diagnosis.md
7. **Comparison and analysis.** Build the table: independent variables, dependent variables, delta versus
   baseline always computed. With several seeds report mean and spread and say how many; for a sweep name
   the trend (monotonic, U-shaped, plateau); flag outliers. Each finding is stated as observation,
   interpretation, implication, next test. See: references/comparison-and-analysis.md
8. **Second opinion (optional).** A different model or a human reading the raw files independently is
   the strongest check. If none is available, do a separate fresh pass yourself and say in the report that
   it was a self-review. Never skip silently. See: references/second-opinion.md
9. **Write the report** from `assets/audit-report.template.md` and hand the integrity status to
   `result-to-claim`, which records it per claim in its `integrity_status` column: PASS as `pass`, WARN as
   `warn`, FAIL as `fail`, and `unavailable` when no audit was run.

## Output

An audit report: overall verdict (PASS, WARN, FAIL), the six integrity checks with evidence pointers, the
validity and fairness findings, a result type per run, the comparison table and numbered findings, action
items, the claim impact in plain words, and an explicit statement of what was not checked and whether the
second opinion was independent.

## Boundaries

- Findings carry evidence: a file and line, or the exact number and where it sits. No pointer, no finding.
- A WARN or FAIL does not stop the author; it tags the affected claims so the tag travels with them.
- The audit catches common patterns, not all possible error. It is a safety net, not a guarantee, and says so.
- Do not fix code, relabel results or rerun anything inside the audit. Recommend; the author or
  `experiment-run` acts.
- No reading of private data beyond the paths the author pointed at.
