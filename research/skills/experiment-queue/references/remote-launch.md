# Launching on the GPU host

## 目录

1. Bind the run identifiers
2. Pre-flight
3. Copy files and launch
4. Resume a crashed queue
5. Environment contract in brief

All hostnames, users and paths below are placeholders. Take the real ones from the user's SSH config
(`~/.ssh/config`) and project notes. Never write keys, passwords or tokens into a manifest or a log.

## 1. Bind the run identifiers

Set them once, so every later step (copy, launch, monitor, resume) uses the same paths.

```bash
PROJECT_DIR="${PROJECT_DIR:?set to the local project root}"
RUN_TS=$(date -u +%Y%m%dT%H%M%SZ)
LOCAL_RUN_DIR="$PROJECT_DIR/experiment_queue/$RUN_TS"
mkdir -p "$LOCAL_RUN_DIR"
REMOTE_RUN_REL=".exp_queue/runs/$RUN_TS"      # relative to the remote home, for scp destinations
REMOTE_RUN_DIR="\$HOME/$REMOTE_RUN_REL"       # literal $HOME, expanded on the remote by ssh command strings
```

Keep the manifest and the grid spec in `$LOCAL_RUN_DIR`. Save the identifiers so a later session can resume:

```bash
{ printf 'PROJECT_DIR=%q\n' "$PROJECT_DIR"; printf 'RUN_TS=%q\n' "$RUN_TS";
  printf 'LOCAL_RUN_DIR=%q\n' "$LOCAL_RUN_DIR"; printf 'REMOTE_RUN_REL=%q\n' "$REMOTE_RUN_REL";
  printf 'REMOTE_RUN_DIR=%q\n' "$REMOTE_RUN_DIR"; } > "$LOCAL_RUN_DIR/run_meta.txt"
```

## 2. Pre-flight

- SSH reachable; `conda env list` shows the environment; `cwd` exists on the host.
- Every precondition (checkpoint, dataset, input file) exists, or is produced by an earlier phase.
- At least `max_parallel` GPUs are free (`nvidia-smi`), and `screen` is installed.
- Disk space for logs and results.
- The environment imports what the jobs need. If it was never validated, run one small real task in it first.

If a check fails, tell the user which jobs are blocked and why. Do not launch a partial queue silently.

## 3. Copy files and launch

```bash
python scripts/queue_manager.py --manifest "$LOCAL_RUN_DIR/manifest.json" --dry-run     # local plan check
ssh <host> "mkdir -p \"$REMOTE_RUN_DIR/logs\" \"\$HOME/.exp_queue\""
scp scripts/queue_manager.py scripts/build_manifest.py <host>:.exp_queue/
scp "$LOCAL_RUN_DIR/manifest.json" <host>:"$REMOTE_RUN_REL/manifest.json"
ssh <host> "nohup python3 \"\$HOME/.exp_queue/queue_manager.py\" \
  --manifest \"$REMOTE_RUN_DIR/manifest.json\" --state \"$REMOTE_RUN_DIR/queue_state.json\" \
  --log-dir \"$REMOTE_RUN_DIR/logs\" > \"$REMOTE_RUN_DIR/queue_mgr.log\" 2>&1 &"
```

Notes:

- Use `--log-dir`, not `--log`. Per-job log files drive OOM detection and stale-screen cleanup.
- `scp` destinations use the remote-relative form; `ssh` command strings use `$HOME` (escaped so the remote expands it).
- The scheduler needs only Python 3.9+ on the host. `screen` and `nvidia-smi` must be on the host's `PATH`.
- The scheduler logs `Queue manager started with N jobs`. Confirm that line in `queue_mgr.log` before leaving.
- A `queue_state.json` already in the run directory is read on start: never copy a fresh manifest over a run you want to resume.

## 4. Resume a crashed queue

Only when the user asks. Do not generate a new `RUN_TS`.

```bash
. "$LOCAL_RUN_DIR/run_meta.txt"      # reloads RUN_TS, REMOTE_RUN_REL, REMOTE_RUN_DIR
# re-run only the launch command from section 3, not the mkdir/scp bootstrap
```

On restart the scheduler keeps `running` jobs whose screens are alive, re-evaluates dead ones, and continues
`pending` ones. A state file whose jobs are all `failed_other` from an older scheduler version has nothing to
retry: delete that state file and relaunch the manifest.

## 5. Environment contract in brief

A queue assumes the target environment is already built and works. Reuse the user's confirmed conda environment
and remote directory first; a missing ledger is missing bookkeeping, not a broken environment. Validate with one
small real task that exercises the needed imports, a GPU kernel if relevant, the input paths and writing the
output. Record the command and what you observed in the project's notes. Typical import-time failures:

| Symptom | Likely cause |
|---|---|
| `no kernel image is available for execution` | framework built for an older GPU architecture than this GPU |
| `ModuleNotFoundError` for an unlisted package | a dependency skipped by a `--no-deps` install |
| wrong torch or numpy version after install | a later package's pin won; reinstall the pinned one afterwards |
| `libfoo.so: cannot open shared object file` | compiled library not on `LD_LIBRARY_PATH` |
| 80 threads on a 4-CPU allocation | `os.cpu_count()` reports the host; set `OMP_NUM_THREADS` and `MKL_NUM_THREADS` |

Permission, authentication, network or driver failures are not fixed by rewriting training code. After two
targeted repairs of the same environment problem with no progress, stop and report the missing prerequisite.
