---
name: safe-debug
description: >-
  Diagnoses failures and suspicious research results with evidence before patching. Use when investigating tracebacks,
  CUDA OOM, NaN loss, failed replication, missing signals and inconsistent metrics, including 报错,
  训练崩了, 显存不足, 结果太好, 结果对不上 or 异常结果. Proposes the smallest fix and records changes
  that affect experimental meaning or comparability.
metadata:
  stage: run
---

# safe-debug

## Overview

Diagnose first, edit later. The skill reads the error or symptom, narrows the likely cause with evidence, states the smallest safe fix, and waits for approval. A debug fix is not a research contribution: if a fix changes experiment meaning or comparability, say so explicitly.

## When to use

- A traceback, terminal error, CUDA OOM, checkpoint load failure, shape mismatch, NaN loss or other concrete failure in training or inference.
- The user wants root-cause narrowing and a minimal patch plan before code changes.
- A result is surprising, contradictory or implausible. Start with the [abnormal result mode](references/investigating-anomalous-results/workflow.md) before changing parameters or reporting the result.

## When NOT to use

- A repository walkthrough with no active failure: `paper-reproduction`.
- Speculative adaptation, refactors or trying ideas: `research-explore`.
- Failures of the reproduction flow itself (selection, setup): `paper-reproduction` uses this skill for the failing command.
- LaTeX or thesis build errors: `latex-toolkit`.

## Core procedure

1. Read the error carefully; ask for the full traceback and the command that produced it if missing.
2. Optionally run the helper to classify and draft the outputs: `python scripts/safe_debug.py --error-file <log> | --error-text "<text>" [--output-dir <dir>] [--json]`. Treat its category as a first guess and verify against the code.
3. State the likely cause category, the evidence (log lines, file and line), and the smallest safe fix. Do not edit repository code.
4. Require patch approval. For a managed project use the current `experiment-pipeline` repair scope, keep the attempt count across sessions and revalidate changed inputs. Otherwise ask before editing. Preserve the previous version.
5. After an approved patch, re-run only the failing step and report the result; record whether the fix touches data, split, metric, loss or model semantics.

See: references/debug-policy.md

## Output

`debug_outputs/DIAGNOSIS.md`, `PATCH_PLAN.md`, `status.json`. Pitfalls to check against: `references/research-pitfall-checklist.md`.

## Boundaries

- No code edits before approval; no drift into broad refactoring or silent exploration.
- Never hide that a fix changes scientific meaning or comparability.
- Do not fabricate log lines or outputs; quote what was actually produced.
