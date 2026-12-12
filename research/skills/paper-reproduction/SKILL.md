---
name: paper-reproduction
description: >-
  README-first reproduction of deep learning paper repositories: scan the repo, pick the smallest documented inference or evaluation target, prepare a conservative environment, run it under bounded execution, and write an auditable repro_outputs/ bundle with evidence, deviations and blockers. Also covers papers whose code or settings are missing or partial, and a read-only repository analysis mode. Use when the user asks to reproduce, replicate or re-run a paper or repository, gives a GitHub or arXiv link with reproduction intent, or says 复现论文, 复现代码, 跑通仓库, 复现实验.
metadata:
  stage: run
compatibility: Requires Python 3.11+ and Git for the bundled orchestrator; target repositories may need extra reviewed dependencies, network access or accelerators.
---

# paper-reproduction

## Overview

Guide README-first reproduction toward the smallest trustworthy run with auditable evidence. Preserve documented meaning; record assumptions, deviations and blockers instead of changing semantics to manufacture success. Process success alone is never reproduction success: `result-match` is awarded only against explicit expected metrics and a stated tolerance.

Read-only analysis mode (`references/repo-analyze.md`): map model structure, training and inference entrypoints, configs and likely insertion points of a deep learning repository, and flag suspicious implementation patterns as unverified heuristics, without modifying code or running heavy jobs. Use it when the user wants to understand a repository before changing or reproducing it (读懂仓库, 分析代码结构, entrypoint map).

This skill owns the whole reproduction flow: intake, setup, a bounded run of inference/evaluation/smoke, the evidence bundle, and the case where official code or settings are missing.

## When to use

- A paper repository with a README and a documented command to reproduce.
- A paper with partial or no official code (see the missing-code branch below).
- The user wants evidence, not just "it ran": commands, logs, deviations, comparability.

## When NOT to use

- A concrete traceback or failure: `safe-debug`.
- Training startup, short run, full kickoff or resume: `experiment-run` (reproduction hands off to it).
- Trying new ideas on top of a repo, sweeps, or candidate improvements: `research-explore` (never mix its output with a reproduction report).
- Designing new experiments for the author's own method: `experiment-plan`; running them: `experiment-run`.
- Summarizing a paper: `paper-deep-reader`.

## Core procedure

For a managed project, use only read-only repository analysis before G2. Check implementation scope and dispatch experiments through `experiment-pipeline`. The standalone orchestration commands cannot override a managed project.

Fast path for a routine bounded run (scripts live in `scripts/`, run from this skill directory):

1. Read the target README and only the test, config and source needed to understand the documented command.
2. `python scripts/orchestrate_repro.py --repo <repo> --plan-only --agent-output` (add any user timeout bound such as `--timeout`). Review `command_candidates`, the selected `cmd-XX`, the side-effect contract, the selection fingerprint and `reviewed_run_args`. Evidence goes to `<repo>/repro_outputs` unless `--output-dir` is given.
3. Show the author the selected command, its cost and its stop condition, and get an explicit go-ahead before anything long, remote, paid or destructive.
4. Run it: `--run-selected --command-id <cmd-XX> --plan-fingerprint <fingerprint> --agent-output`. `--timeout` limits the target command; do not wrap the orchestrator in an equal or shorter outer timeout, because it needs time to terminate children and write evidence. A changed command set fails closed; setup and download commands are never target candidates.
5. `python scripts/orchestrate_repro.py --repo <repo> --verify-output --agent-output`. Read detailed evidence files only when verification fails or the result is partial or blocked.
   `evidence_valid` requires the target to be a Git worktree (the source-unchanged check reports `unavailable` otherwise); if it is not, run `git init` and commit first, or accept that this one check cannot pass and say so.
6. Deliver the bounded result and stop. Optional stages are not automatic follow-up work.

Target selection order: documented inference, then evaluation, then training startup or partial verification, and full training only after explicit confirmation (via `experiment-run`). README guidance is primary; when README and paper conflict, record the conflict and resolve only the narrow reproduction-critical gap from primary paper sources (see `references/paper-assisted-reproduction.md`).

Pause and ask before changing dataset, split, checkpoint, preprocessing, metric, loss, model semantics, or their interpretation.

Patch boundary: prefer no repository edits. Try arguments, environment variables, path fixes and dependency pins before code changes; never hide a fix; state whether it changes scientific meaning or comparability; keep edits on a `repro/YYYY-MM-DD-short-task` branch and record them in `PATCHES.md`. See `references/patch-policy.md`.

First-use diagnostics: `python scripts/doctor.py [--repo <repo>] [--require-module <name>]` (read-only; installs nothing).

### Missing or partial code

When the official code, training script, hyperparameters or dataset are missing, walk the seven-stage flow in order and do not advance until each stage passes: paper acquisition, code discovery, gap analysis, implementation, dataset acquisition (substitution is labelled), smoke runs, replication. Each stage has a reference under `references/missing-code/` (`01-paper-fetch.md` to `07-replicate.md`). Final label per metric: matched within a stated tolerance, gap with a hypothesis, or fundamental disagreement. Every full run goes through `experiment-run` first.

See: references/output-spec.md

### Reference map

Loading detail only when needed: workflow judgment `references/agent-operating-principles.md`; scientific judgment `references/research-rigor-principles.md`, `references/deep-learning-experiment-principles.md`, `references/research-safety-principles.md`; scan and command extraction `references/repo-scan-rules.md`; environment and assets `references/env-policy.md`, `references/assets-policy.md`; run evidence `references/reporting-policy.md`; host with short tool deadlines `references/agent-job.md`; README annotation `references/readme-annotation-policy.md`.

## Output

`repro_outputs/` with `SUMMARY.md`, `COMMANDS.md`, `LOG.md`, `SCIENTIFIC_CHANGELOG.md`, `COMPARABILITY_REPORT.md`, `status.json`, `ANNOTATED_README.md` (original README byte-for-byte outside inserted evidence blocks) and `PATCHES.md` if repository files changed. Templates are in `assets/`. Distinguish verified fact from inference. After the run, `result-audit` checks fairness and confounders, and `result-audit` applies before any result is reported as reproduced.

## Boundaries

- Never fabricate results, logs or metrics; a claim needs a pointer to the raw output.
- Nothing expensive, remote, paid or irreversible starts without the author's explicit go-ahead; never ask for or print credentials.
- Do not inspect `orchestrate_repro.py` or `_bundled/` on a normal success path; inspect only for a concrete blocker or unresolved safety question.
- No score chasing and no silent protocol changes. An exploration result is not a reproduction result.
- `_bundled/` holds the runtime helpers this skill needs (hash-checked by `doctor.py`); do not edit them.
