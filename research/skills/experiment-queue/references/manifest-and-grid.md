# Manifest, grid spec and job states

## 目录

1. Manifest format
2. Grid spec
3. Phases and dependencies
4. Job state machine
5. Rules the validator enforces

## 1. Manifest format

`manifest.json` is what `queue_manager.py` reads. Write it by hand or generate it with `build_manifest.py`.

```json
{
  "project": "my_grid",
  "cwd": "<REMOTE_PROJECT_DIR>",
  "conda": "my_env",
  "gpus": [0, 1, 2, 3],
  "max_parallel": 4,
  "gpu_free_threshold_mib": 500,
  "oom_retry": {"delay": 120, "max_attempts": 3},
  "phases": [
    {"name": "distill", "depends_on": [], "jobs": [
      {"id": "s200_N64", "cmd": "python run.py --seed 200 --n 64", "expected_output": "results/s200_N64.json"}
    ]}
  ]
}
```

- `cwd`: remote project directory. `conda`: environment name (letters, digits, `_ . / -` only).
- `conda_hook` (optional): path to the conda binary, or a full `eval "$(... shell.bash hook)"` string. If absent the
  scheduler uses the environment variable `CONDA_HOOK`, then common install paths, then `PATH`.
- `gpu_free_threshold_mib`: a GPU counts as free below this memory use. Raise it on shared servers.
- `${GPU}` inside `cmd` is replaced by the assigned GPU index; `CUDA_VISIBLE_DEVICES` is also set.
- Preconditions such as "checkpoint exists" are expressed as an earlier phase plus `expected_output`, or checked
  during pre-flight.

## 2. Grid spec

Instead of 36 hand-written jobs:

```json
{
  "project": "grid", "cwd": "/w", "conda": "e", "gpus": [0, 1], "max_parallel": 2,
  "phases": [
    {"name": "teach", "grid": {"N": [384, 512]},
     "template": {"id": "teacher_N${N}", "cmd": "python train.py --n ${N}", "expected_output": "ck/teacher_N${N}.pt"}},
    {"name": "student", "depends_on": ["teach"], "grid": {"N": [384, 512], "seed": [42, 200, 201]},
     "template": {"id": "s${seed}_N${N}", "cmd": "python distill.py --n ${N} --seed ${seed}",
                  "expected_output": "results/s${seed}_N${N}.json"}}
  ]
}
```

The Cartesian product of `grid` becomes the phase's jobs (above: 2 + 6). A phase without `grid` is one job.
Run `python scripts/build_manifest.py --config grid.json --output manifest.json`. See `assets/grid_spec.example.json`.

## 3. Phases and dependencies

`depends_on` must be a list of phase names (a bare string is accepted and normalised). A phase starts only after
every job in the phases it depends on is terminal, meaning `completed` or `stuck`. A phase's status becomes
`completed` at the end of a scheduler step, so the next phase launches on the following poll.

## 4. Job state machine

```
pending -> running -> completed
                   -> failed_oom -> pending (after oom_retry.delay, up to max_attempts) -> ... -> stuck
                   -> failed_other -> stuck        (no automatic retry)
```

Completion is decided in this order: expected output exists (glob allowed) means `completed`; OOM marker in the
job log means `failed_oom`; screen and process alive means still `running`; process gone but screen lingering,
or screen gone, with no output means `failed_other`. Output beats everything: a stale screen with its output
present is `completed`.

## 5. Rules the validator enforces

Both `build_manifest.py` and `queue_manager.py` (at launch and in `--dry-run`) reject a manifest with:

- no phases, an empty phase, duplicate phase names, an unknown `depends_on`, or a dependency cycle;
- a job id that is not `[A-Za-z0-9][A-Za-z0-9_.-]*` (it becomes a `screen` session name) or is duplicated;
- a job without `cmd` or without `expected_output` (it could never be detected as finished and would end `stuck`);
- an unresolved `${name}` placeholder, other than `${GPU}` in `cmd`;
- an unsafe conda environment name, an empty `gpus` list, or a non-positive `max_parallel`.
