# Failure modes and what to do

## 目录

1. OOM handling
2. Stale screens
3. Wave races
4. Stuck jobs
5. Known failure modes
6. Why this exists

## 1. OOM handling

The scheduler matches `CUDA out of memory` or `torch.OutOfMemoryError` in the job's log tail. Then it marks the job
`failed_oom`, kills the screen, waits `oom_retry.delay` seconds, and requeues it as `pending` (a free GPU is chosen at
launch time, which may be a different one). After `oom_retry.max_attempts` launches the job becomes `stuck`.
If the same configuration OOMs on a free GPU, the configuration is too large: lower the batch size or enable
gradient checkpointing in the job command, in a new approved manifest; do not raise `max_attempts` to hide it.

## 2. Stale screens

Every poll, for each running job: output exists means `completed` and the screen is killed; screen alive but the
recorded process gone and no output means `failed_other` (stale screen, e.g. a hung upload after Python exited), the
screen is killed and the job is parked as `stuck`.

## 3. Wave races

A new wave must not start before the previous one settles: all current processes exited, no stale screens, GPU
memory below the threshold, and the next jobs' inputs present. The scheduler enforces this with its
per-GPU bookkeeping (a GPU already assigned to a running job is never reused, even if `nvidia-smi` still shows it
idle right after launch) and its phase status handshake.

## 4. Stuck jobs

`stuck` jobs are never retried by the scheduler. The operating agent's move:

1. Read each stuck job's log and the `error` in the state file.
2. If the same failure repeats across jobs, suspect the command, the environment or the data, not the queue.
3. At most one clean rebuild of an agent-written wrapper or attempt script is fine. Never delete or rewrite the user's own
   source, the manifest, the queue state, logs or results.
4. Report to the user with the failing command, the log excerpt and what you tried. Hand off for decisions about the
   experiment itself or the environment; for the traceback itself use `safe-debug`.

Dependents of a stuck phase still launch (stuck is terminal). Check before trusting a dependent phase's results.

## 5. Known failure modes

| Situation | What happens | What to do |
|---|---|---|
| SSH drops while the queue runs | the scheduler is under `nohup` and keeps running | reconnect, fetch the state file |
| another user takes a GPU | the scheduler waits for a free one, never pre-empts | wait, or ask the user to change `gpus` |
| remote disk full | writes fail, jobs end `stuck` | free space, then relaunch from a fresh state file |
| job id with spaces or shell characters | rejected by validation | use letters, digits, `_ . -` |
| job without `expected_output` | rejected by validation | name the file the job writes |
| scheduler process killed | state is on disk | resume (see remote-launch) |

## 6. Why this exists

In multi-seed grid experiments the wall-clock goes to engineering friction, not science: stale screens that block the
next wave, OOM on a GPU whose previous job has not released memory yet, a student launched before its teacher
checkpoint exists, and multi-seed analysis code rewritten every batch. This package schedules the first three and leaves
the analysis to `result-audit`.
