# Run manifest

## 目录

1. What it records
2. Fields
3. COMPLETE and PARTIAL
4. Commands
5. Limits

## 1. What it records

One JSON file per run, written by `scripts/run_manifest.py run`, in `<run-root>/<experiment_id>/<run_id>/` next to
`run.log` and `environment.json`. It states how a result was produced so `result-audit` can check it and a reader can
reproduce it. It records execution facts only: no verdict, no interpretation.

## 2. Fields

| Field | Meaning |
|---|---|
| `run_id`, `experiment_id` | identity |
| `card_path`, `card_sha256` | which card, and its exact bytes |
| `command` | the argument list that ran (no shell) |
| `started_at`, `ended_at`, `exit_code`, `timed_out` | outcome; a failed or timed-out run is still recorded (124 = timeout, 127 = could not start) |
| `code_identity` | git commit, whether tracked source or config is dirty, hashes of the code and config directories, command hash |
| `configuration_identity` | card revision, method variant, config tree hash |
| `data_identity` | datasets and seed protocol copied from the card |
| `artifacts` | log, metric files and other outputs, each with sha256 and size |
| `environment_path`, `environment_sha256` | Python, platform, GPU, installed packages |
| `manifest_completeness`, `missing_declarations` | COMPLETE or PARTIAL, and exactly what is missing |

## 3. COMPLETE and PARTIAL

Managed v1.1 records use a content-addressed, checked local source and configuration snapshot.
They include the actual frozen command and duration. Check the snapshot, execution card, environment,
output hashes and original input before reusing a result. A recorder exit of zero only means a
manifest exists. Inspect the child exit, timeout and completion contract separately.
Existing v1.0 files keep the following Git-based interpretation.

PARTIAL is set when any of these is missing: git commit (not a checkout), clean source (uncommitted changes in the
code or config directories), `seed_protocol`, `datasets`, a declared metric or artifact file that does not exist, or raw
metrics for a paper-eligible card. Do not describe a PARTIAL run as reproducible. Fix the gap (commit, declare the
seeds) and re-run if the result is to be used as evidence.

## 4. Commands

```
python scripts/run_manifest.py run --card card.json --run-root runs --code-dir src --config-dir configs \
    --metric-file results/metrics.json --artifact results/model.pt --timeout-seconds 3600 -- python train.py --seed 1
python scripts/run_manifest.py validate runs/E0001/run-xxxx/run_manifest.json --check-files
```

The command runs without a shell, in the current directory. The script refuses an unapproved card before running
anything. Use a relative `--run-root` and run from the project root so paths in the manifest stay portable.
`--check-files` detects a log or metric file edited after the run.

## 5. Limits

The hashes show that files are unchanged since the run; they do not make a result correct. Seeds only help if the code
uses them. GPU nondeterminism can still differ between runs.
