# train-run

Use this standalone procedure outside managed projects. Managed projects go through
`experiment-pipeline` with bounded trial and formal cards. A short run needs positive steps and
finite metrics. The real command must carry the requested step cap and resume checkpoint.
Startup success alone cannot qualify a trial.
Use `--metric-file <new.json>` to require a new metrics artifact inside the repository.
Repeat `--require-metric loss` or another metric name for the scalars the check needs.
Without a file, required metrics must appear in this run's log.

> Merged skill. This file was the `SKILL.md` of `train-run` before it was merged into `experiment-run`.
> Paths such as scripts/, references/ and assets/ are relative to the `experiment-run` skill root.
> Original trigger: Conservative execution of a selected training command with bounded evidence: startup verification, short-run verification, full kickoff or resume, recording command, config, seed, log, checkpoint, status and metric evidence to train_outputs/. Use when the user wants to start, smoke-test or resume a training run of a deep learning repository, says 跑训练, 启动训练, 先试跑一下, 断点续训, or when paper-reproduction reaches a training target.


## Overview

Executes one already-selected training command in escalating steps and normalizes the evidence: startup verification, then a short run, then (only on explicit approval) a full kickoff or resume. It records partial, blocked, resumed and kicked-off states clearly and keeps reproducibility context (config, seed, checkpoints, logs, metrics, runtime assumptions).

## When to use

- A training command is chosen and should be run conservatively.
- Startup verification, short-run verification, full kickoff, or resume with a checkpoint.
- A structured status of a training run for later audit.

## When NOT to use

- Choosing the reproduction target, environment setup, or inference/evaluation-only runs: `paper-reproduction`.
- Exploratory sweeps, speculative variants or idea implementation: `research-explore`.
- Batch or multi-seed queues over SSH: `experiment-queue`; planning the experiments: `experiment-plan`; the author's experiment cards: the main procedure in `SKILL.md` (it uses this training mode for the launch steps of a card whose run is a training command).
- A crash needing diagnosis: `safe-debug`. A surprising result: `safe-debug` (abnormal result mode).

## Core procedure

Run from this skill directory. Escalate one step at a time and stop to report between steps.

1. **Startup verification** (default): `python scripts/run_training.py --repo <repo> --command "<cmd>" --run-mode startup_verification --timeout <seconds>`. Confirms the command starts, reads data and produces the first log lines.
2. **Short run**: `--run-mode short_run_verification` (optionally `--max-steps N`). Confirms loss and metrics move sensibly.
3. **Full kickoff or resume**: `--run-mode full_kickoff` or `--run-mode resume --resume-from <checkpoint>`. **Before this step state the command, the expected duration and resource cost, the stop condition and where checkpoints go, and wait for the author's explicit go-ahead.** For multi-config or multi-seed jobs prefer `experiment-queue`.
4. Read the printed JSON (`status`, `stop_reason`, `observed_metrics`, `best_checkpoint`, `runtime_dir`) and the logs under `train_outputs/_runtime/`. A monitoring-window timeout stops the child and is reported as `partial`, not as a result.
5. Write the bundle: save the context JSON and run `python scripts/write_outputs.py --context-json <file> --mode train --output-dir <repo>/train_outputs`.

Useful flags: `--lane trusted|explore` (use `explore` only for the labelled exploration lane), `--dataset`, `--checkpoint-source`, `--shell-mode direct|native` (native shell syntax needs explicit opt-in), `--no-gpu-monitor`, `--model-profile-json`.

Details: references/training-policy.md

## Output

`train_outputs/SUMMARY.md`, `COMMANDS.md`, `LOG.md`, `SCIENTIFIC_CHANGELOG.md`, `COMPARABILITY_REPORT.md`, `status.json`, plus `_runtime/<run_id>/` (state, events, stdout, stderr). Judgment references: `references/deep-learning-experiment-principles.md`, `references/research-rigor-principles.md`, `references/research-pitfall-checklist.md`. Before any result is reported, apply `result-audit`.

## Boundaries

- Never start a long, remote, paid or irreversible run without the author's explicit go-ahead; never print credentials.
- Do not change dataset, split, metric, loss or model semantics to make a run succeed; record any deviation.
- `scripts/shared/` is the runtime helper set (copy of the one bundled in `paper-reproduction`); do not edit it.
- Monitoring is process-level only; the skill does not promise GPU health or convergence.
