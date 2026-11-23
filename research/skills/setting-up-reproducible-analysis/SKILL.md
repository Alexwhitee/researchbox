---
name: setting-up-reproducible-analysis
description: >-
  Sets up an isolated, reproducible workspace before analysis or experiments run: detect or create an
  isolated worktree, pin the environment with a lockfile, fix and record one global random seed, keep raw
  data immutable and checksummed, and verify the baseline reproduces. Use when starting analysis work that
  needs isolation, before executing a planned experiment, or when the user says 环境固定, 随机种子, 可复现,
  数据校验和, set up a reproducible workspace.
metadata:
  stage: run
---

# Setting Up a Reproducible Analysis

## Overview

Make the analysis happen in an isolated workspace that another person, or future you, can reproduce exactly: the
same code, environment, seed and immutable input data.

**Core principle:** a result you cannot reproduce is not a result. Set up reproducibility before running anything.

Announce at the start: "Using setting-up-reproducible-analysis to set up an isolated, reproducible workspace."

## When to use

- Starting analysis or experiment work that needs isolation from the current branch.
- Before executing a planned experiment (`experiment-plan`, `experiment-run`).
- A result must be rerun later by someone else, or `result-audit` will need to rerun it.

## When NOT to use

- Installing a particular research repository's environment from its README for reproduction:
  `paper-reproduction`.
- Choosing what to run: `experiment-plan`.
- A run that crashed: `safe-debug`.
- Reporting seeds and runs in a paper: `stats-audit`.

## Steps

### Step 0: Detect existing isolation

Before creating anything, check whether the work is already in an isolated workspace.

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
git rev-parse --show-superproject-working-tree 2>/dev/null   # non-empty means a submodule
```

If `GIT_DIR != GIT_COMMON` and not a submodule, the work is already in a linked worktree: skip to Step 2. If they
are equal, it is a normal checkout; ask the author whether to create an isolated worktree unless a preference
is already stated, and honor it. If declined, work in place and continue to Step 2.

### Step 1: Create the isolated workspace

Use a native worktree tool of the host if one exists. Otherwise:

```bash
git check-ignore -q .worktrees 2>/dev/null || echo ".worktrees/" >> .gitignore
git worktree add ".worktrees/$BRANCH_NAME" -b "$BRANCH_NAME"
cd ".worktrees/$BRANCH_NAME"
```

If `git worktree add` fails with a permission error, tell the author and work in the current directory.

### Step 2: Pin the environment

Detect and set up one environment: `environment.yml` (conda), `requirements.txt` or `pyproject.toml` (a venv),
`renv.lock` (R). If no environment file exists, create one and record exact versions (a lockfile,
`pip freeze`, `conda env export`, `renv::snapshot()`), and the language runtime version. An analysis run
against unpinned dependencies is not reproducible. `python scripts/repro_setup.py env` prints the interpreter,
the platform and the installed package versions as a record to commit.

### Step 3: Fix random seeds

Set a single global seed and record it (it also belongs in the experiment plan). Everything stochastic must use
it: sampling, splits, bootstrap, model initialization, cross-validation folds, data-loader workers.
`python scripts/repro_setup.py seed-snippet` prints a snippet for Python (hash seed, `random`, NumPy, and
PyTorch or TensorFlow if you use them). A fixed seed makes one run repeatable; reporting variance still needs
several seeds (see `stats-audit`).

### Step 4: Data provenance and immutability

- Raw data is immutable. Put it under `data/raw/` and treat it as read-only. Every transform writes a new artifact
  under `data/derived/`. Never edit raw data in place.
- Record provenance: where each raw file came from, when, which version or query, and a checksum.

```bash
python scripts/repro_setup.py checksum data/raw          # writes data/raw/CHECKSUMS.sha256
python scripts/repro_setup.py checksum data/raw --verify  # later: detects silent changes
```

Keep raw and derived separate so a reviewer can see what came in and what was made.

### Step 5: Verify a clean baseline

Before adding new work, confirm the workspace starts clean and existing analyses reproduce (run the existing
tests, or rerun an existing analysis and compare outputs). If existing results do not reproduce, report it and
ask whether to fix the baseline first: new findings cannot be attributed to new work on a broken start.

### Report

```
Workspace ready at <path> (branch <name>)
Environment pinned: <python 3.x / conda env>, lockfile recorded
Seed fixed: <SEED>
Raw data: <N files>, checksummed, read-only
Baseline: <reproduces / N tests pass>
Ready to execute <topic>
```

## Quick reference

| Situation | Action |
|---|---|
| Already in a linked worktree | Skip creation (Step 0) |
| In a submodule | Treat as a normal repository |
| Host has a worktree tool | Use it |
| No environment file | Create one and record a lockfile |
| Stochastic step | Use the recorded global seed |
| Need to transform raw data | Write a derived artifact; never edit raw |
| Baseline does not reproduce | Report and ask before proceeding |

## Boundaries

Never run an analysis against unpinned dependencies, leave seeds unset for anything stochastic, edit raw data in
place, or skip the baseline check. Always detect existing isolation first. Do not create a worktree or install
packages into the global interpreter without the author's go-ahead; prefer a virtual environment.
