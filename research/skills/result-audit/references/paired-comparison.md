# Paired comparison audit

Run from the base for run-manifest paths. Supply a fresh output name. All paths in the specification and manifests must resolve inside the evidence root.

```bash
python scripts/audit_scan.py compare comparison.json --root /path/to/project --out comparison-report.json
```

```json
{
  "claim_id": "C1",
  "experiment_id": "E0001",
  "purpose": "final",
  "metric": "accuracy",
  "evaluation_split": "test",
  "keys": ["unit_id", "seed"],
  "evaluation_units": "plans/test-units.csv",
  "frozen_at": "2026-01-01T09:00:00+08:00",
  "selection_sets": [{"split": "validation", "units": "plans/selection-units.csv"}],
  "baseline": {
    "manifest": "runs/E0001/run-base/run_manifest.json",
    "results": "results/base.csv",
    "controls": {"dataset_version": "v1", "metric_definition": "exact correctness", "tuning_budget": "4 trials"}
  },
  "candidate": {
    "manifest": "runs/E0001/run-candidate/run_manifest.json",
    "results": "results/candidate.csv",
    "controls": {"dataset_version": "v1", "metric_definition": "exact correctness", "tuning_budget": "4 trials"}
  }
}
```

## Managed two-arm jobs

For a managed job approved with `paired`, pass its `run_manifest.json` directly to the same compare command. The execution card fixes the controls, evaluation units and selection lists before launch. Each unit list has one row per `unit_id`. Write `baseline.csv` and `candidate.csv` beside `metrics.json` with columns `unit_id,split,value`. Both CSVs must reproduce the primary metric and baseline in the summary. The controller registers both files. Only this frozen layout can use the same receipt for both arms. An ordinary two-run specification still requires distinct runs.

## Inputs and output

The evaluation plan CSV contains the key columns. Both result CSVs contain these keys plus `split` and `value`. Accuracy consumes 0/1 correctness and reports accuracy fractions and `delta_percentage_points` (candidate minus baseline). Median consumes positive values and reports each median and `candidate_over_baseline`. Median comparisons require matching controls named `workload`, `environment`, `warmup`, `resource_limit` and `unit`. Use a composite key when units repeat under different seeds or repetitions. Each selection CSV has a `unit_id` column with the original item identity. Use an empty selection list when no settings were selected using data.

Register the planned unit list with each run via `--artifact` and that run's result via `--metric-file`. For a final comparison use an approved JSON execution card with `paper_evidence_eligible: true`. The planning card can still be YAML. Take the frozen date from the recorded plan and fill in generated run paths after execution.

Changed artifact hashes, failed runs, mismatched units or controls, and recorded selection leakage are `FAIL`. Missing provenance is `WARN`. Both exit with code 1. A pass checks the records supplied and the arithmetic. Review the selection history and comparability independently and use `stats-audit` for uncertainty. Exploratory reports are ineligible for formal evidence.

Use the report in the existing ledger field, for example `comparison-report.json#delta_percentage_points`. Store the reported value at full precision. A report with stale sources, an ineligible run, the wrong claim ID or a mismatched metric cannot support a `yes` or `partial` row.
