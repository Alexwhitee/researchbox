# Monitoring running experiments

## 目录

1. Queue state first
2. What is running
3. Output of a single job
4. Result files
5. Optional: experiment tracker (W&B)
6. Summarise, then interpret
7. Cost and polling rules

## 1. Queue state first

If a queue is active, the state file is the source of truth:

```bash
ssh <host> 'cat "$REMOTE_RUN_DIR/queue_state.json"' > queue_state.json      # use the recorded REMOTE_RUN_DIR
python scripts/queue_status.py queue_state.json --stuck
```

Exit code: 0 all completed, 1 something stuck or failed, 2 still pending or running, 3 file unreadable.
`--json` gives counts for scripts; `--markdown summary.md` writes the final report.

## 2. What is running

```bash
ssh <host> "screen -ls"
```

For a non-queue run, or to cross-check, also `nvidia-smi` for memory use. A rented-GPU provider has its own
status command; use the provider's documented CLI with the user's own configuration.

## 3. Output of a single job

```bash
ssh <host> "screen -S <name> -X hardcopy /tmp/screen_<name>.txt && tail -50 /tmp/screen_<name>.txt"
```

If `hardcopy` fails, read the job's log file in the run directory (`logs/<job_id>.log`). Queue jobs always have one.

## 4. Result files

```bash
ssh <host> "ls -lt <results_dir>/*.json 2>/dev/null | head -20"
ssh <host> "cat <results_dir>/<latest>.json"
```

Fetch and parse the JSON or CSV rather than reading numbers off a terminal.

## 5. Optional: experiment tracker (W&B)

Only if the project uses Weights & Biases and the user has configured it. Pull the training loss curve,
the evaluation metrics at the latest checkpoint, the learning-rate schedule and the run state with the W&B
Python API on the host, for the project and run id the user gives you. Look for divergence, plateaus and
unexpected schedules. Skip this step entirely when no tracker is configured.

## 6. Summarise, then interpret

Show raw numbers before any reading of them:

| Experiment | Metric | Delta vs baseline | Status |
|---|---|---|---|
| baseline | X.XX | n/a | done |
| method A | X.XX | +Y.Y | done |

Then interpret: compare against the right baseline (same configuration), flag negative deltas, NaN and
divergence, say which runs are still going (progress bars, iteration counts), and suggest the next step.
If a result looks wrong, read the training log for errors before concluding anything, and use
`safe-debug` (abnormal result mode) before touching hyperparameters.

## 7. Cost and polling rules

- Waiting on a long job is a natural place for a scheduled check (a loop or a cron-style reminder). Such a check reads
  status and judges only machine-checkable completion: exit code, file exists, epoch logged. It never judges quality.
- Do not wrap the queue scheduler itself in a second polling loop. It already polls every 60 s and holds the wave-transition
  logic; an uncoordinated second clock races it.
- If the user rents GPUs by the hour, report the running cost, and when every job is done and results are downloaded,
  remind the user to release the instance. Idle billing is the user's money.
- Any notification channel (chat, email) is the user's own optional configuration; do nothing if none is set up.
