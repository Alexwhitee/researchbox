# Evaluation protocol for CS experiments

Use this mode when planning how two implementations will be compared. Start with the existing experiment card. Keep its claim ID, its author approval, the change under test, and its evidence label.

## Define the comparison before running

1. State the task, baseline and proposed change. Define the evaluation unit (item, query, workload case, run, or another unit) and the pairing key. For repeated runs, add seed or repetition to the unit ID as needed. Keep the primary metric, its direction, unit and aggregation explicit. Declare the pass, fail and inconclusive conditions and record when the protocol was frozen.
2. For model evaluations, record dataset versions and splits, unit IDs, seeds, baseline tuning budget, and which variables stay fixed for the ablation. Register the data used to select models, thresholds, prompts or settings. Keep a separate set for final evaluation wherever selection occurred. If the method is deterministic, use the existing card's reason for seed protocol being inapplicable.
3. For systems, record workload version, environment, warmup, resource limits, repetitions and measurement units. Keep quality or correctness conditions and workload mix comparable. Use the measurement protocol and budget declared in the card.
4. Put the planned pairing keys in a CSV. For comparisons that will be mechanically audited, have both runs register this input with `run_manifest.py --artifact` and register their per-unit CSV with `--metric-file`. Each raw row needs the split, key columns and metric value. Keep those files separately for each run. Record the run-manifest paths in the comparison specification once the runs finish.
5. Send the comparison to `result-audit`. Exploratory runs stay `PRELIMINARY_NON_PAPER`. A formal comparison must first satisfy the card's completion conditions and the applicable scientific and statistical checks.

Use `accuracy` for per-unit correctness and `median` for positive repeated measurements in the optional mechanical comparison mode. Other metrics can use this planning guide with the project's own analysis procedure.
