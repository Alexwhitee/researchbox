# Implementation checks before running

## 目录

1. Evaluation integrity
2. Code self-review list
3. Optional second-model review
4. Remote execution notes

## 1. Evaluation integrity

Checked at write time, and again by `result-audit` later. Writing and judging the same code is the weak point, so the
author of the code does not clear its own integrity.

- Ground truth comes from the dataset split, never from a baseline or backbone model's output.
- The same ground truth and the same metric code for every compared method; use the task's official eval script when
  one exists.
- No score rescaling by the model's own max or min. Standard normalisation across all methods, and report raw scores
  next to normalised ones.
- Every number you report traces to a real output file. A tracker row is DONE only when the output exists.
- Scope is stated honestly: a 2-scene pilot is "pilot (N=2)", not "comprehensive". State N datasets, N seeds, N configs.

## 2. Code self-review list

- Are all hyperparameters in the card exposed as arguments or config, and do their values match the card?
- Is the seed fixed and controllable, and is the seed protocol (which seeds) what the card says?
- Are results saved as JSON or CSV, with the config and seed inside the file?
- Does the code match the method description (loss, architecture, data split, evaluation)?
- Any OOM risk, numerical instability, or leakage between train and test?
- Does the run write only inside its own run directory?

## 3. Optional second-model review

If the user has a second model available (a different model family is better than the same one), send it the card, the
method description and the code, and ask it to find bugs with severity and the exact fix, and to say plainly when
something is correct. Cap it at two fix-and-review rounds. If no second model is available, review in a fresh pass
yourself and write "self-review only" in the handoff. Do not skip silently.

## 4. Remote execution notes

- Use the host the user named in their SSH configuration; do not invent or store hosts and keys.
- Run long jobs in `screen` or `tmux` with `tee` to a log, so a dropped connection does not kill them.
- Copy results back, then verify the files exist before updating the tracker.
- Large batches go to `experiment-queue`.
