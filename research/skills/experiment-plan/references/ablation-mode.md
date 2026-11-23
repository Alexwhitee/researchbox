# 目录 / Table of contents

1. When ablation mode applies
2. Single-variable isolation
3. Reviewer-perspective design
4. Choosing a matrix
5. Resource estimate and feasibility cut
6. Config stubs and execution order
7. Analysis plan, decided in advance
8. Checklist

## 1. When ablation mode applies

Only after the main result supports the claim: `result-to-claim` returned supported or partial for
the claim, or the author explicitly asks, or a reviewer-style pass found missing ablations. Every
ablation card carries an `unlock_condition` naming that verdict and depends on the P0 main-result
card; the validator refuses to let an ablation start while its dependency is unfinished.

## 2. Single-variable isolation

Each ablation changes exactly one variable. For every factor:

1. Define the factor (loss, component, learning rate, architecture block).
2. List its levels (for example CE, focal, VAR).
3. Fix everything else and write down what stays constant (seed, data split, epochs, hardware).
4. Predict the outcome before running and say why.

Row template:

| Run id | Factor | Value | Fixed config | Expected outcome |
|---|---|---|---|---|

Do not create ablations for components identical to the baseline (no-op ablations). Config-only
ablations come before those needing code changes. Component removal or replacement ranks above
hyperparameter sweeps.

## 3. Reviewer-perspective design

Design the list as a rigorous reviewer would, before filtering by engineering convenience:

1. Isolate the contribution of each novel component.
2. Answer the questions reviewers will certainly ask.
3. Test sensitivity to key hyperparameters.
4. Compare against natural alternative design choices.

For each ablation record: name (what to change), what it tests, what we expect if the component
matters, and priority (1 must-run to 5 nice-to-have). Also note the reviewer questions the set
covers and the experiments that seem useful but add no insight (skip those). No "just try it" runs.

## 4. Choosing a matrix

- **Full factorial:** few factors (at most 3) and few levels (at most 3 each).
- **Sequential elimination:** many factors; single-factor ablations first, then combine winners.
- **Latin square or sampled design:** full factorial is too expensive.

Compute total runs before committing: runs = product of the levels; GPU-hours = runs times hours
per run.

## 5. Resource estimate and feasibility cut

Estimate GPU-hours, API cost (tokens times price), wall-clock time with dependencies and GPU
availability, and storage. Flag a plan above the budget. Cut by priority and re-prioritize rather
than dropping silently, and say what each cut costs in evidence. Check which ablations need code
changes, which can run in parallel, and which are config-only.

## 6. Config stubs and execution order

Read the project's existing configs first and match format, key names, output directory layout and
tracking integration (wandb, tensorboard). Order: baselines, then main method, then ablations by
suggested information gain. Name runs descriptively (`ablation-no-module-X`). Smoke-test every
ablation before the full run (the actual launching is `experiment-run` or `experiment-queue`).

## 7. Analysis plan, decided in advance

Before running define: primary and secondary metrics, the comparison (paired test, bootstrap
interval), how failed or crashed runs are treated, and the tables and plots to produce. Statistics
reporting standards are in `stats-audit`.

## 8. Checklist

- [ ] Each ablation changes exactly one variable
- [ ] Baseline defined and run with the same setup
- [ ] Resource estimate within budget
- [ ] Config stubs match the project format
- [ ] Analysis plan written before execution
- [ ] Seeds fixed
- [ ] Negative results will be recorded
