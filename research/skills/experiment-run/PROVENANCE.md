# Provenance: experiment-run

## Sources

| Project | Path | Used for |
|---|---|---|
| build-research-evidence | `.agents/skills/experiment-runner/SKILL.md`, `tools/runner.py`, `schemas/run_manifest.schema.json`, `templates/experiment_card.yaml`, `docs/PROTOCOLS.md`, `docs/ROLE_HANDOFFS.md` | execute-only-approved-cards rule, authority limits, run manifest fields and PARTIAL/COMPLETE logic, completion contract |
| Auto-claude-code-research-in-sleep (subset) | `skills/experiment-bridge/SKILL.md` | plan-to-code workflow: sanity first, debug budget (2 patches then 2 rebuilds), evaluation ground-truth warning, tracker update, milestone order |
| same | `skills/shared-references/experiment-integrity.md` | prohibited patterns and evaluation-type labels |
| same | `skills/shared-references/compute-env-contract.md` | rule that environment failures are not fixed by rewriting training code |

## Taken

The rules and structure of the four ideas above, restated in new text.

## Adapted

- `scripts/run_manifest.py` is a standalone rewrite of `runner.py` and its schema check. The source needs that
  project's state registry, YAML tooling and schema validator; this version needs only the Python standard library,
  takes an approved card file directly, and adds a `validate` command with `--check-files`. Manifest fields and the
  PARTIAL logic follow the source. Added: refusal of unapproved cards before anything runs, command-not-found and
  timeout recorded, declared-but-missing metric files listed, missing git commit and dirty source listed.
- The bridge's reviewer-backend plumbing, plugin rescue calls, notification and cloud-GPU lifecycle steps are
  reduced to an optional, disclosed second-model review and a rule to release rented instances.
- Cards are JSON (YAML accepted with PyYAML) instead of the source's registry-bound YAML.

## Original

SKILL.md wording, `references/*.md`, the card template, `tests/test_run_manifest.py` (13 tests).

## Omitted

The state registry, budget tracker, human-gate state machine and role views of build-research-evidence; the idea,
review-loop and Workflow numbering of the bridge; vast.ai and Modal specifics; W&B training-check integration
(see `experiment-queue` monitoring for the optional tracker step).

## Not tested

Remote and GPU execution. The manifest script is tested locally (13 tests). `git` commit and dirty detection was
tested only in a non-repository temporary directory, where the manifest correctly comes out PARTIAL.

## Chain integration (2026-11)

- When NOT to use: records that for a training-command card this skill keeps the card and manifest and uses train-run for startup, short run and kickoff.


## Merged skill: train-run

Merged into `experiment-run` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `train-run`.

## Provenance: train-run

### Sources

RigorPilot-Skills: `skills/run-train` (SKILL.md, `scripts/run_training.py`, `scripts/write_outputs.py`, `references/training-policy.md`), `shared/scripts/` (runtime_runner, model_adapter, command_utils, resource_monitor, write_run_bundle), shared references (deep-learning-experiment-principles, research-rigor-principles, research-pitfall-checklist). Tests: `test_train_output_rendering.py`.

### Taken

Scripts and policy unchanged except as below.

### Adapted

- SKILL.md rewritten with this project's layout and routing.
- `run_training.py` and `write_outputs.py`: shared-module lookup now reads `scripts/shared/` next to the script, so the folder works alone.
- `scripts/shared/` duplicates `paper-reproduction/_bundled/shared/scripts/`; the five pairs are registered in `scripts/check_shared_sync.py`.

### Omitted

`test_training_lane_routing.py` (drives the reproduction orchestrator; kept with paper-reproduction), the source's registry and acceptance docs.

### Not tested

GPU runs, real training jobs, resume from a real checkpoint, NVIDIA telemetry. Tested on CPU fixtures: startup verification, a nonzero exit (OOM text) and a monitoring-window timeout.

### Chain integration (2026-11)

- When NOT to use: records that experiment-run calls this skill for the launch steps of a card whose run is a training command.


## ResearchBox workflow updates

The opt-in managed path uses this skill’s existing persistent runtime and supports stable run IDs and campaign cancellation markers.
