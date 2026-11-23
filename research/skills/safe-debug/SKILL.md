---
name: safe-debug
description: >-
  Conservative diagnosis of deep learning research failures before any patching: given a traceback, CUDA OOM, checkpoint load failure, shape mismatch, NaN loss or training failure, narrow the root cause, propose the smallest fix, and require explicit approval before editing, keeping debug fixes separate from research contributions. Use when the user pastes an error, says 报错, 训练崩了, loss 是 NaN, 显存不足, or asks why a run failed and wants a diagnosis first.
metadata:
  stage: run
---

# safe-debug

## Overview

Diagnose first, edit later. The skill reads the error or symptom, narrows the likely cause with evidence, states the smallest safe fix, and waits for approval. A debug fix is not a research contribution: if a fix changes experiment meaning or comparability, say so explicitly.

## When to use

- A traceback, terminal error, CUDA OOM, checkpoint load failure, shape mismatch, NaN loss or other concrete failure in training or inference.
- The user wants root-cause narrowing and a minimal patch plan before code changes.

## When NOT to use

- A result that is merely surprising or implausible with no crash: `investigating-anomalous-results`.
- A repository walkthrough with no active failure: `paper-reproduction`.
- Speculative adaptation, refactors or trying ideas: `research-explore`.
- Failures of the reproduction flow itself (selection, setup): `paper-reproduction` uses this skill for the failing command.
- LaTeX or thesis build errors: `latex-toolkit`.

## Core procedure

1. Read the error carefully; ask for the full traceback and the command that produced it if missing.
2. Optionally run the helper to classify and draft the outputs: `python scripts/safe_debug.py --error-file <log> | --error-text "<text>" [--output-dir <dir>] [--json]`. Treat its category as a first guess and verify against the code.
3. State the likely cause category, the evidence (log lines, file and line), and the smallest safe fix. Do not edit repository code.
4. Ask for explicit approval before any patch. For medium or high change scope, recommend a savepoint or branch first.
5. After an approved patch, re-run only the failing step and report the result; record whether the fix touches data, split, metric, loss or model semantics.

See: references/debug-policy.md

## Output

`debug_outputs/DIAGNOSIS.md`, `PATCH_PLAN.md`, `status.json`. Pitfalls to check against: `references/research-pitfall-checklist.md`.

## Boundaries

- No code edits before approval; no drift into broad refactoring or silent exploration.
- Never hide that a fix changes scientific meaning or comparability.
- Do not fabricate log lines or outputs; quote what was actually produced.
