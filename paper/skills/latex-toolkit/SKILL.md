---
name: latex-toolkit
description: >-
  Handles the LaTeX side of a paper project: inspects the template and
  bibliography setup, compiles and triages the log into a short issue list,
  edits prose without breaking citations, labels, math or macros, runs a
  rhythm pass, and prepares arXiv and camera-ready packages. Use when the user
  asks to compile a paper, fix LaTeX errors or overfull boxes, edit a .tex
  file safely, package for arXiv, or prepare a camera-ready version.
license: MIT
metadata:
  stage: submit
---

# LaTeX Toolkit

## Overview

Writing skills decide what a paper says. This skill keeps the source that
carries it buildable, editable and uploadable. It has four jobs: know the
project (template, engine, bibliography backend), build it and read the log,
change prose without damaging structure, and package it for a deposit or a
camera-ready upload.

Three helper scripts do the mechanical parts, so the model only reasons about
what they report. All use the standard library and run on Windows and Linux.

| Script | Purpose |
|---|---|
| `scripts/compile_paper.py` | Inspect, compile, triage `.log` into an issue list |
| `scripts/verify_edit.py` | Prove a prose edit left cites, refs, labels, math, numbers untouched |
| `scripts/prose_rhythm.py` | Report monotone sentences, filler phrases, stock transitions |
| `scripts/pack_arxiv.py` | Preflight and zip the files an arXiv upload needs |

Resolve the script directory from this file's location. Run each script with
`--help` first.

## When to use this skill

- "Compile this paper", "why does it not build", "fix the overfull hbox".
- "Edit this paragraph in my .tex without breaking anything."
- "Make the prose read less monotone", on a draft that is already complete.
- "Package for arXiv", "prepare the camera-ready", "check the source before upload".
- "Which bibliography style and engine does this template need?"

## When NOT to use this skill

- The task is wording quality, tone or Chinese-to-English rewriting: use `paper-polish`.
- The task is a review of logic, grammar, figures and LaTeX style conventions
  such as `~\cite` and label naming: use `review-simulator` (manuscript check mode)
  (its `latex-rules.md` owns the style rules; this skill owns the tooling).
- The task is venue limits, anonymity or checklist compliance: use `venue-compliance`.
- The task is checking that references are real and correct: use `citation-checker`.
- The task is drafting content: use `paper-writer` or `survey-paper-writer`.

## Core procedure

### Step 1: inspect before touching anything

Run `python scripts/compile_paper.py --project-dir <dir> --inspect`. It reports
the main file, document class and options, packages, bibliography backend and
style, `\input` tree, missing inputs, missing figures, missing `.bib` files and a
suggested engine. Treat the document class as a constraint: never change class
options, margins, fonts or spacing to save space.
See: references/template-and-engine.md

### Step 2: build and triage

Run `python scripts/compile_paper.py --project-dir <dir>`. It prefers
`latexmk`, falls back to engine plus `bibtex` or `biber`, and prints a capped
list: errors with line numbers, missing files, undefined citations and
references, multiply defined labels, overfull boxes, page count. Exit 0 is
clean, 1 means issues, 2 means the build could not run.

If no TeX install exists, say so plainly and offer the two substitutes: build
on Overleaf and feed the downloaded log to `--parse-log`, or run `--inspect`
and review the source statically. Do not claim a build passed that did not run.

Fix in this order: the first fatal error (later errors are often cascades),
missing files, undefined citations, undefined references, duplicate labels,
then overfull boxes. Rebuild after each group. A second build is normal after
fixing references.
See: references/log-triage.md

### Step 3: edit prose safely

Before any edit, save the original text. After it, run
`python scripts/verify_edit.py before.tex after.tex`. A non-zero exit means a
protected item changed, and the edit is not delivered until the change is
explained to the user or reverted. The edit rules are in the reference.
See: references/safe-editing.md

### Step 4: rhythm pass (optional, after drafting is complete)

Run `python scripts/prose_rhythm.py file.tex` to list candidates, then revise
section by section by hand: vary sentence and paragraph length, cut fillers and
stock transitions, keep every citation attached to its original claim. Finish
with `verify_edit.py`. Never run this during first drafting.
See: references/rhythm-pass.md

### Step 5: package

For arXiv: compile once so the `.bbl` exists, then run
`python scripts/pack_arxiv.py --project-dir <dir>` for the preflight, and add
`--out paper.zip` only when it reports no blockers. For a camera-ready upload,
follow the checklist.
See: references/arxiv-packaging.md
See: references/camera-ready.md

## Output

- After inspect: a five-line project summary and the engine and bibliography choice.
- After build: the triage list, what was fixed, what remains, and the exact
  command and exit code. State whether the final build was clean.
- After an edit: the verify_edit result, plus any change the user must approve.
- After packaging: preflight blockers and warnings, archive path and file count.

## Boundaries

- Never delete, rename or overwrite the user's files without confirmation;
  write build artifacts and archives beside the source or in a path the user names.
- Never hand-edit a generated `.bbl`, `.aux` or `.log` to make a build pass.
- Never alter citation keys, labels, numbers or math as a side effect of prose edits.
- Never upload or submit anything. Packaging produces a file; the author submits it.
- Template and venue rules change each cycle. When a rule matters (page limit,
  style file version), cite the template's own instructions or the official call
  and tell the user to re-check it.
