# repo-analyze

> Merged skill. This file was the `SKILL.md` of `repo-analyze` before it was merged into `paper-reproduction`.
> Paths such as scripts/, references/ and assets/ are relative to the `paper-reproduction` skill root.
> Original trigger: Read-only analysis of a deep learning research repository: map model structure, training and inference entrypoints, configs and likely insertion points, and flag suspicious implementation patterns as unverified heuristics, without modifying code or running heavy jobs. Use when the user wants to understand a repo before changing or reproducing it, asks for a code walkthrough, entrypoint map, or architecture overview, or says 读懂仓库, 分析代码结构, 看看这个项目怎么跑.


## Overview

Prefer structural understanding over action. The skill reads a repository, summarizes where training, inference and evaluation start, how configs relate to scripts, and where a change could be inserted. Suspicious patterns are reported as heuristics, never as confirmed bugs.

## When to use

- Understanding a deep learning repository before changing, reproducing or extending it.
- A map of model structure, entrypoints, configs and insertion points.
- A conservative review of risky implementation patterns (data leakage hints, eval/train mode, seed handling, metric computation).

## When NOT to use

- Running the documented command and collecting evidence: the reproduction procedure in `SKILL.md`.
- An active traceback or failure: `safe-debug`.
- Trying changes or ideas on the code: `research-explore`.
- Environment setup or asset download: part of the reproduction procedure in `SKILL.md`.
- Summarizing the paper rather than the code: `paper-deep-reader`.

## Core procedure

1. Read the README and the files it points to; do not run training or evaluation.
2. Run the lightweight static helper: `python scripts/analyze_project.py --repo <repo> [--output-dir <dir>] [--json]`. Optional `--analysis-context-json` passes extra context from an earlier stage.
3. Read the entrypoints it names and confirm by reading code; correct the helper where it is wrong.
4. Write `analysis_outputs/SUMMARY.md` (structure, entrypoints, configs, insertion points), `RISKS.md` (heuristics with file and line pointers, each marked unverified) and `status.json`.
5. Keep recommendations low-ego and review-friendly: say what to check, not what is broken.

Details: references/analysis-policy.md

## Output

`analysis_outputs/SUMMARY.md`, `RISKS.md`, `status.json`. Use `references/research-pitfall-checklist.md` for what to look at and `references/research-rigor-principles.md` for the rigor stance.

## Boundaries

- Never patch repository code; never claim a pattern is a confirmed bug without evidence from running or reading the specific path.
- No heavy jobs by default. The static helper only reads files.
- Do not own final reproduction outputs; hand findings to the reproduction procedure in `SKILL.md` or to `research-explore` as input.
