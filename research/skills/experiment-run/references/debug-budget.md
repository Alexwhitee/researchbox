# Debug budget

## 目录

1. The budget
2. Diagnosing a failure
3. What does not count as a code bug
4. Reporting

## 1. The budget

For a sanity or real run that fails: up to 2 patches on the same failure, then up to 2 clean rebuilds, 4 attempts in
total. A clean rebuild rewrites only the attempt's own generated code from the plan; it never touches the plan, the
tracker, the user's own source, collected data or results. A third patch on top of two wrong ones is usually worse
than a rebuild. Two rebuilds failing the same way usually mean the plan or the environment is wrong; say so.

## 2. Diagnosing a failure

Read the traceback, stderr and log first. Then classify:

| Failure | First move |
|---|---|
| OOM | smaller batch, gradient checkpointing, fewer workers |
| ImportError | install the missing package into the project environment (virtual environment, not global) |
| FileNotFoundError | fix the path or fetch the data the card names |
| CUDA error | check GPU visibility and driver; smaller model |
| NaN or divergence | lower the learning rate, check preprocessing; if the cause is unclear, `safe-debug` (abnormal result mode) |

Never give up on the first failure: most crashes are mechanical. But a failure whose cause you cannot establish goes
to the plan owner, not into another blind patch.

## 3. What does not count as a code bug

Missing access, authentication, a firewalled network, or an old driver are environment problems. Rewriting the
training script does not fix them. After two targeted repairs of the same environment problem with no progress, stop
the preparation loop and report the missing prerequisite. Keep attempt counts across calls; do not reset them on re-entry.

## 4. Reporting

When the budget is exhausted, report: the failing command, each attempt and what changed, the error logs, your best
hypothesis, and what decision you need. Do not proceed with broken code.
