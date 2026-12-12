---
name: experiment-queue
description: >-
  Runs and monitors large experiment batches (10+ jobs, multi-seed or multi-config grids,
  teacher-then-student phases) on a GPU host over SSH with a detached scheduler: grid-to-manifest
  expansion, OOM-aware retry, stale-screen cleanup, phase ordering, crash-safe state, and progress
  checks. Use when the user says batch experiments, run a grid, multi-seed sweep, 队列实验, 批量跑实验,
  多 seed 网格, 监控实验进度, is it done, or when a single run is not enough.
metadata:
  stage: run
---

# experiment-queue

## Overview

Orchestrates many approved experiment runs on a GPU host (a Linux machine reached over SSH, or the
local Linux box) and watches them. A detached scheduler (`scripts/queue_manager.py`) launches jobs
in `screen` sessions, one per GPU, retries CUDA OOM, parks other failures as `stuck`, enforces phase
dependencies, and writes `queue_state.json` after every step, so it survives a dropped SSH session
and can be restarted. `scripts/build_manifest.py` expands a grid spec into the manifest, and
`scripts/queue_status.py` reads the state file for progress and the summary report.

Managed projects use the strict scheduler through `experiment-pipeline` dispatch on the authorized host.
Require a matching frozen manifest, successful worker receipt, new output, valid prerequisites, deadline and stop file.
Reuse the approved batch without another go-ahead. The standalone procedure below retains its legacy defaults.

The queue only schedules. Whether a result is valid, and what it supports, is decided elsewhere
(`result-audit`, `result-to-claim`). A job counts as `completed` when its expected output file
exists, nothing more.

## When to use

- 10 or more jobs, multi-seed sweeps, grids over several parameters.
- Phase chains: train a teacher, then distill students once every teacher is done.
- OOM-prone configurations on shared GPUs that need delayed retry.
- Checking on running experiments: what is running, what finished, what is stuck.

## When NOT to use

- One experiment or up to about 5 jobs: use `experiment-run`.
- Planning which experiments to run, ablation matrices, cards: use `experiment-plan`.
- A single conservative training launch with startup verification: use `experiment-run`.
- A traceback, NaN loss or OOM you need to understand: use `safe-debug`, then
  `safe-debug` (abnormal result mode) if the result itself looks wrong.
- Judging whether finished results are valid or support a claim: use `result-audit`,
  then `result-to-claim`.
- Modal, Vast.ai or Slurm submission: they have their own orchestration; this scheduler drives
  `screen` on one host.
- Experiments that need a human look between runs.

## Core procedure

1. **Check the input.** Every job must come from an approved experiment card or plan
   (`experiment-plan`). If there is none, stop and ask for it; do not invent jobs.
2. **Build the manifest.** Write a grid spec (JSON, or YAML with PyYAML) and run
   `python scripts/build_manifest.py --config grid.json --output manifest.json`. It validates:
   unique safe job ids, `expected_output` on every job, no unresolved `${...}`, no dependency cycles.
   See: references/manifest-and-grid.md
3. **Dry run, then ask.** `python scripts/queue_manager.py --manifest manifest.json --dry-run`
   prints phases, job counts and rough wave counts without launching anything. Show the user the
   job count, the commands, the GPUs and the estimated GPU-hours, and get an explicit go-ahead.
   Manifest commands run verbatim in a shell on the host: the user approves them.
4. **Pre-flight on the host.** SSH works, the conda environment exists and imports what the jobs
   need, `cwd` exists, preconditions (checkpoints, data) hold, enough GPUs are free. If the
   environment is unproven, run one small real task first (route to `experiment-run`,
   `experiment-run` (reproducible setup mode)). A wave dying at import time means the environment was never
   validated, not that the queue is broken.
5. **Launch detached** with `nohup python3 queue_manager.py --manifest ... --state ... --log-dir ...`
   on the host, after copying the scripts and manifest there; record the run directory so you can
   resume. Hosts, keys and paths come from the user's own SSH config and notes, never from this skill.
   See: references/remote-launch.md
6. **Monitor.** Fetch `queue_state.json` and run `python scripts/queue_status.py queue_state.json --stuck`.
   Do not wrap the scheduler in a second polling loop; it already polls every 60 s and a second
   scheduler races its wave transitions. Polling for visibility is fine.
   See: references/monitoring.md
7. **When jobs are `stuck`**, read the per-job log before anything else. Same failure on many jobs
   usually means a wrong command or environment, not bad luck. Do not requeue blindly.
   See: references/failure-modes.md
8. **Finish.** When every job is `completed` or `stuck`, write the summary
   (`queue_status.py --markdown summary.md`), list the result files, and hand them to `result-audit`.
   Release anything billable (rented GPU instances) once results are downloaded.

## Output

- `manifest.json` and the saved grid spec (reproducibility).
- `queue_state.json`, per-job logs, `summary.md`.
- A short status line: N completed, N stuck (with reasons), result file locations, what the user
  should look at next.

## Boundaries

- Nothing is launched before the user approves the dry-run plan; no job outside an approved card is added.
- For standalone non-strict queues `completed` means "expected output exists". Never report a result as good, or a claim as
  supported, from queue state alone.
- `stuck` is terminal and also releases dependent phases: a failed teacher still lets its students
  launch against a missing checkpoint. Check `stuck` jobs before trusting a dependent phase.
- Never overlap two jobs on one GPU; never launch before memory is below the free threshold.
- Credentials, hostnames and tokens are never written into manifests, logs or this skill's files.
- Optional cross-model review of a manifest or logs, if the user has a second model available, must
  be disclosed as such; if none is available, review it yourself in a fresh pass and say so.
- Real `screen`, `nvidia-smi` and SSH operation are untested in this package; the scheduler logic is
  covered by unit tests against a fake host. Run a 2-job smoke manifest on the real host first.
