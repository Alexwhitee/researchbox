# Optional unattended validation probes

This mode runs on macOS or Linux with the `experiment-run` skill installed beside this skill. For GPU, run the same commands on the authorized Linux host via existing SSH access, with `experiment-queue`, Conda, screen and NVIDIA tools available. Use `screen` or your existing session manager for the controller if it should outlive SSH. Each worktree can host one campaign at a time. Use a dedicated clean checkout of the approved commit, a fresh output directory outside it, and a trusted evaluator prepared by the author.

## Inputs

Supply a JSON campaign. This mode reads the following fields from the existing campaign and variant shapes.

```json
{
  "current_research": "branch@APPROVED_COMMIT",
  "dataset": "retrieval-dev",
  "evaluation_source": {
    "path": "evaluate.py",
    "validation_path": "data/validation.json",
    "split": "validation",
    "primary_metric": "accuracy",
    "metric_goal": "maximize"
  },
  "compute_budget": {"max_runtime_hours": 1},
  "variant_spec": {
    "base_command": "python evaluate.py --data {validation} --metrics {metrics} --seed 17",
    "variant_axes": {"top_k": ["10", "5", "20"]},
    "axis_flag_map": {"top_k": "--top-k"}
  },
  "unattended": {
    "backend": "local",
    "baseline_results": "/path/to/prior-baseline.json",
    "baseline_values": {"top_k": "10"},
    "probe_timeout_seconds": 120,
    "max_probes": 4
  }
}
```

- Use the full Git commit or an unambiguous abbreviated commit. The named evaluator must be tracked. Use a validation file or a manifest that fixes the validation data. Relative input paths resolve within the project. The baseline and each probe's metric JSON contain the same `dataset`, `split`, and a finite numeric primary metric, for example `{"dataset":"retrieval-dev","split":"validation","accuracy":0.78}`.
- The fixed command runs directly. The two placeholders are standalone arguments. Axis settings use `--flag=value`; the default flag derives from each axis name. Axis and value order determines the search order. Carry fixed seeds and other evaluation controls in the command or the pinned evaluator.
- Set `unattended.backend` to `linux-gpu`, add `unattended.gpus` (allowed indices), `unattended.conda` (existing environment), and `compute_budget.max_gpu_hours` for GPU execution. One probe runs at a time.
- The checkout, named evaluator, baseline and validation input are verified. This is a controller for a reviewed command, not a sandbox. Only make allowed validation data available to the experiment and use an evaluator that honors the declared split. Keep secrets out of command arguments and manifests.

## Commands

Run from the skill directory and substitute actual paths. Preview and approve on the executing host.

```bash
python scripts/campaign_runner.py plan --repo /path/to/project --campaign /path/to/campaign.json --output-dir /path/to/run
python scripts/campaign_runner.py run --repo /path/to/project --campaign /path/to/campaign.json --output-dir /path/to/run --approve APPROVED_FINGERPRINT
python scripts/campaign_runner.py status --output-dir /path/to/run
python scripts/campaign_runner.py stop --output-dir /path/to/run
python scripts/campaign_runner.py resume --output-dir /path/to/run
```

`plan` only reads and prints. The author reviews the target, fixed command, allowed variables, input identities and budgets before supplying the fingerprint. The controller first tries one-variable neighbors of the baseline, then of the best valid probe. It skips the baseline and already attempted configurations. A failed run cannot win even if it wrote a metric file. Each run has a reserved budget and separate manifest, logs and raw metrics. The wall-clock limit includes queue wait and offline time. GPU time is charged for started attempts within their reserved execution window. A stop request reaches active managed processes through the persistent runtime and reconciles a disconnected controller on the same host. An uncertain launch pauses the campaign for inspection and never triggers an automatic duplicate.

Read `brief.md` for the termination reason, evidence coverage and proposed next step, or `state.json` for exact status and budget. All outputs are `PRELIMINARY_NON_PAPER`. Use the existing formal experiment workflow to evaluate any promising result.
