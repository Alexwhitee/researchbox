---
name: research-explore
description: >-
  Explicitly authorized exploration anchored to a baseline and frozen evaluation, with source-backed idea ranking, isolated changes and short candidate runs. Use when asked to try improvements, variants or sweeps, or for 探索改进, 做几组变体, 跑消融候选. Includes an opt-in mode for 无人值守探索 of approved validation-only parameter values.
metadata:
  stage: run
---

# research-explore

## Overview

Exploration is hypothesis work. Novelty and significance stay hypotheses until literature contrast, ablation evidence and fair comparison exist. The skill keeps the exploratory lane strictly separate from the trusted baseline, never promises autonomous discovery or a novelty proof, and writes candidate-only evidence. It merges campaign coordination, bounded code adaptation (`scripts/_skills/explore-code`) and short exploratory run planning (`scripts/_skills/explore-run`).

## When to use

Only when both are true:

- The author has explicitly authorized exploration (candidate-only work, isolated branch or worktree, sweep, several variants, exploratory ranking).
- A durable `current_research` anchor exists: a branch, commit, checkpoint, run record or trained local model state.

## When NOT to use

- Reproducing a paper's documented result: `paper-reproduction`. Never mix its report with exploration output.
- Trusted training startup, short run, kickoff or resume: `experiment-run`.
- Reading the repository without changing it: `paper-reproduction`. Diagnosing a crash: `safe-debug`.
- Designing the experiments for the author's own method: `experiment-plan`; deciding what the results support: `result-to-claim`; planning ablations once claims pass: `experiment-plan`.
- Open-ended brainstorming with no frozen campaign: `research-idea`.

## Core procedure

For a managed project, inspect the repository read-only before G2. Use `experiment-pipeline workspace` before modifying an idea's code or configuration, and use the managed trial path for execution. Standalone exploration commands cannot authorize formal work or bypass project scope.

Two loops. Outer: understand the repo, freeze task, dataset, evaluation and budget, preserve the author's ideas, map sources, gate ideas, decide whether the next experiment is worth running. Inner: one bounded candidate change or run, smoke-check, collect evidence, rank against the anchor, stop or return to the outer loop. Stop at explicit blockers, unclear scientific meaning, exhausted budget, a missing anchor or evaluation, or a human checkpoint.

1. Confirm the `current_research` anchor and the explicit exploration authorization; if either is missing, stop and ask.
2. Accept a legacy `variant_spec` or a higher-level `research_campaign` (minimal core: `current_research`, `task_family`, `dataset`, `benchmark`, `evaluation_source`, `sota_reference`, `compute_budget`). Freeze them for the campaign.
3. Build only the repo understanding the campaign needs (`paper-reproduction`, or `--include-analysis-pass`).
4. Optionally run bounded, cache-first source lookup (local curated literature such as a Zotero export first, then seed sources and locators, then optional web lookup). It resolves sources; it is not an open-ended literature search (`literature-search` does that).
5. Preserve the author's ideas, optionally add a few single-variable seed ideas, and rank with explicit gates and score breakdowns. If the top ideas are too close or cannot be decomposed into auditable units, stop for a checkpoint.
6. Plan: `python scripts/orchestrate_explore.py --repo <repo> --current-research <branch@commit> --output-dir <dir> [--research-campaign-json <file> | --variant-spec-json <file>] [--include-analysis-pass]`. Planning inspects a temporary checkout of the baseline and creates no experiment branch. For an external research anchor, `--base-commit` pins the code baseline. It is required before execution.
7. **Executing variants** (`--run-selected-variants`, `--max-executed-variants`, `--variant-timeout`) needs the author's explicit go-ahead after you state the variants, their cost and the stop conditions. Execution creates or reuses the selected idea's branch and worktree beside the repo. `--experiment-branch` sets an explicit name for that idea and baseline. Real training goes through `experiment-run` with `--lane explore`.
8. Write the bundle (`scripts/write_outputs.py`) to `explore_outputs/` (`CHANGESET.md`, `TOP_RUNS.md`, `SCIENTIFIC_CHANGELOG.md`, `COMPARABILITY_REPORT.md`, `status.json`), plus `analysis_outputs/` and `sources/` when produced. Rank by real evidence first (command status, observed metrics, artifacts, smoke results), then by expected gain, cost and rollback ease.

See: references/ai-research-explore-policy.md

## Optional unattended validation probes

Use [unattended probes](references/unattended-probes.md) only when the author explicitly requests this mode. Preview the frozen scope with `campaign_runner.py plan`, then start it with the author-approved fingerprint. It uses the installed `experiment-run` and, on Linux GPU, `experiment-queue`. Reports remain exploratory. Ordinary one-off exploration uses the procedure above.

References by need: campaign schema `references/research-campaign-spec.md`; run-level matrix `references/explore-variant-spec.md`; the observe-ground-design-compare cycle `references/research-thinking-loop.md`; novelty and SOTA statements `references/research-rigor-principles.md`; ideas `references/idea-evaluation-framework.md`; source mapping `references/source-mapping-policy.md`, `references/sources-naming-policy.md`; smoke validation `references/smoke-validation-policy.md`; code and run leaf policies `references/explore-code-policy.md`, `references/explore-run-policy.md`; metrics and ablation discipline `references/deep-learning-experiment-principles.md`.

## Output

Candidate-only records under `explore_outputs/`. Every report states that results are candidates, names the anchor and the frozen evaluation, and lists how to roll back each change. Use `result-audit` to review promising candidates and `experiment-plan` to design formal follow-up.

## Boundaries

- Keep work on an isolated branch or worktree; never modify the trusted baseline; no broad multi-module rewrites or metric-surface edits by default.
- Never present an exploratory gain as reproduction success; never claim novelty, contribution or SOTA superiority from exploration alone.
- Nothing long, remote, paid or irreversible runs without the author's explicit go-ahead; no credentials.
- External lookup is optional and free-first; missing API keys must not block the flow, and `seed_only` records are weak evidence.
- `scripts/shared/scripts/` and `scripts/_skills/` are bundled helpers (copies of the RigorPilot runtime); do not edit them.
