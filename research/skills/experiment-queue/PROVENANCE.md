# Provenance: experiment-queue

## Sources

| Project | Path | Used for |
|---|---|---|
| Auto-claude-code-research-in-sleep (subset) | `skills/experiment-queue/` (SKILL.md, `scripts/queue_manager.py`, `scripts/build_manifest.py`) | scheduler, grid expansion, job state machine, OOM and stale-screen handling, wave rules |
| same | `skills/monitor-experiment/SKILL.md` | monitoring steps, summary table, tracker (W&B) step, cost reminders |
| same | `skills/shared-references/compute-env-contract.md` | environment reuse and validation notes, symptom table (condensed) |
| same | `skills/shared-references/external-cadence.md` (idea only) | rule not to wrap the scheduler in a second polling loop |

## Taken

The scheduler design and logic of `queue_manager.py` and `build_manifest.py`; the manifest and grid format; the
state machine; the monitoring workflow.

## Adapted

- `queue_manager.py`: manifest validation (unique safe job ids, mandatory `expected_output`, no unresolved
  placeholders, cycle detection), `--dry-run`, shell-quoting of screen and conda names, timezone-aware timestamps,
  atomic state write via `os.replace`, UTF-8 file I/O, a `CONDA_HOOK` environment variable (the old
  `ARIS_CONDA_HOOK` is still read).
- `build_manifest.py`: JSON grid specs work without PyYAML, validation before writing, `conda_hook` and
  `gpu_free_threshold_mib` are carried through.
- New `queue_status.py` replaces the `ssh | jq` one-liner and writes the summary report.
- New `tests/test_queue.py` (23 tests against a fake host).
- The source's long launch-path resolution chain (repo installers, symlinks, global pointer files) is replaced by
  copying the two scripts to the host.
- The cross-model reviewer and the chat-notification step are optional, disclosed and left to the user's setup.

## Original

All wording of SKILL.md and references; the boundaries section.

## Omitted

Vast.ai and Modal lifecycle instructions, the notification-config step, the session-audit rationale, the
installer shims and repo-specific resolver layers, and the build-spec/ledger/agent-follows-doc material of the
compute contract beyond the short notes in `remote-launch.md`.

## Not tested

Real `screen`, `nvidia-smi`, conda activation and SSH. Scheduler logic is tested only against a fake host.


## ResearchBox workflow updates

The opt-in strict queue profile is original ResearchBox code for unattended campaigns. The existing manual scheduler provides its execution backend.
