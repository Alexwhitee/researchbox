---
name: experiment-run
description: >-
  Implements and executes approved experiment cards or plan items, locally or on one GPU host,
  with a sanity run first, a bounded debug budget, and a run manifest recording command, commit,
  config, seed, environment, logs, metrics and hashes. Use when the user says implement the
  experiments, run this experiment, deploy the plan to the GPU, 实现实验, 跑实验, 从计划到跑实验,
  or has an approved experiment plan or card ready to execute. Also covers conservative
  training runs and reproducible setup: startup check, short run, full kickoff or resume, isolation,
  pinned dependencies, seeds and raw data hashes. Also use for 可复现环境 or 固定随机种子.
metadata:
  stage: run
---

# experiment-run

## Overview

Turns an approved experiment card (or plan item) into code, a sanity run, the real runs and a run manifest.
Two environments: **local** (no GPU needed) and **one remote GPU host** over SSH. It executes; it does not
choose what to test, change claims, priorities, budgets or stop conditions, and it does not decide what a result
means. Execution facts go to `result-audit`; claim judgement goes to `result-to-claim`.

## When to use

- Starting, smoke-testing or resuming a documented deep learning training command (startup check, short run, full kickoff or resume, evidence under `train_outputs/`, also the training step reached from `paper-reproduction`): training mode, read `references/train-run.md` and its `scripts/shared/` helpers.
- An approved card or experiment plan exists and needs implementing and running.
- One-off runs and small batches (up to about 5 jobs per milestone).
- Recording how a run was produced (manifest) so it can be audited or reproduced.

## When NOT to use

- No plan or card yet, or changing the experiment design: `experiment-plan`.
- 10 or more jobs, multi-seed grids, phase chains, OOM retry, watching a queue: `experiment-queue`.
- Reproducing a paper's repository from its README: `paper-reproduction`.
- A traceback or an impossible-looking number: `safe-debug` (runtime failure or abnormal result mode).
- Judging validity or what a result supports: `result-audit`, `result-to-claim`.

## Core procedure

In a managed project, use `experiment-pipeline` to check implementation scope before editing and to dispatch each frozen batch. The workflow uses this skill's runtime. Standalone commands below are for other projects. Never ask again for an unchanged valid grant. Record missing authority in the automatic handoff.

For an isolated, reproducible environment or a pre-run seed and data check, use
[reproducible setup mode](references/setting-up-reproducible-analysis/workflow.md).
When moving on to an actual run, follow the approved experiment-card procedure below.

1. **Read the card and check it is runnable.** It must be approved and state: purpose, datasets and split, compared
   systems, metrics, seed protocol, budget, success and rejection criteria, stop condition. Refuse and name the
   missing field if the card is a draft, over budget, or blocked by an unfinished dependency. A template is in
   `assets/experiment_card.template.json`. See: references/card-and-limits.md
2. **State the plan and ask.** List the code to write, the commands, where they run (local or the GPU host), the
   estimated cost and the stop condition. Get an explicit go-ahead before anything costly, remote or paid.
3. **Implement.** Reuse existing code first. Hyperparameters via arguments or a config file, fixed controllable seeds,
   results written as JSON or CSV, original data and checkpoints untouched. Evaluation must score against the
   dataset's real ground truth with the same procedure for every compared method, never against another model's
   output. See: references/implementation-checks.md
4. **Self-review before running.** Every hyperparameter in the card is reflected; the code matches the method
   description; the metric is computed correctly; the split has no leakage. An optional second-model review is
   allowed; if none is available, do the review in a fresh pass and record that it was a self-review.
5. **Sanity run first.** The smallest stage of the plan: the loop runs, metrics are computed and saved, memory is
   within bounds, the output format is what the audit expects. Never launch the full suite before this passes.
6. **Debug within budget.** Up to 2 patches on the same failure, then up to 2 clean rebuilds of the code this run
   generated, then stop and report with all error logs. Environment, permission, network or driver failures are not
   fixed by rewriting training code. See: references/debug-budget.md
7. **Run the approved items.** Local: run directly. Remote: run on the GPU host the user named in their own SSH
   configuration, in `screen` or `tmux`, with a log file. Start no more than the card allows; do not add runs.
8. **Write the manifest for each run** with `scripts/run_manifest.py`:
   `python scripts/run_manifest.py run --card card.json --run-root runs --code-dir src --config-dir configs --metric-file results/m.json -- <command>`.
   `validate` checks it, and `--check-files` re-hashes the files. A `PARTIAL` manifest means something is undeclared
   (no git commit, dirty source, missing seed protocol or metrics): never call such a run reproducible.
   See: references/run-manifest.md
9. **Update the tracker and stop.** Record status per run in the project's experiment tracker. Stop when the card's
   completion contract is decided; extra runs need a named evidence gap and the user's approval.
10. **Hand off.** Give the manifests, logs, metric files and execution exceptions to `result-audit`. Report facts,
    not the interpretation you would like.

## Output

- Code and configs, the run folders with `run.log`, `environment.json`, `run_manifest.json`.
- An updated tracker and a short results table with raw numbers and each run's status.
- A one-paragraph handoff: what ran, what failed and why, which manifests are PARTIAL.

## Boundaries

- Run only what an approved card allows. No new experiments, no lowered seed counts, no changed metrics, baselines or
  budgets without the user's approval.
- Nothing remote, long, paid or destructive starts without an explicit go-ahead; give the command, the cost and the
  stop condition first. Credentials, hosts and keys come from the user's own configuration, never from files here.
- A failed run stays on record with its log and manifest. Do not delete failed attempts or quietly re-run until a
  number looks good.
- Preliminary or proxy runs are labelled as such and never presented as formal evidence.
- Exploration beyond the card (new variants) is `research-explore`, labelled as exploration.
- Rented GPU instances are released once results are downloaded.
- Untested here: real remote execution and GPU runs. The manifest script is tested locally only.
