---
name: survey-paper-writer
description: >-
  Plans and writes a survey or review article as a paper: freezes scope and
  contribution, designs a taxonomy, keeps per-paper literature notes, drafts
  sections only from verified sources, builds comparison tables and figures,
  and runs a quality gate before delivery. Use when the user asks to write a
  survey, review article, or tutorial paper, to plan its taxonomy and outline,
  or to continue an existing review manuscript.
license: MIT
metadata:
  stage: write
---

# Survey Paper Writer

## Overview

A survey is a paper whose contribution is organization and judgment: a scope
a reader can trust, a taxonomy that makes the field legible, comparisons that
were not available before, and open problems the evidence supports. This skill
drives that genre from scope freeze to a built manuscript.

It is not the search engine and not the citation auditor. Searching and
evidence synthesis belong to `literature-review-zh` (deep research mode); checking that references are
real belongs to `citation-checker`; building the LaTeX belongs to
`latex-toolkit`. This skill owns the plan, the taxonomy, the notes discipline,
the drafting of the survey's sections, and the final gate.

Working files live in a project folder the author owns: `plan.md`,
`notes/literature-notes.md`, `notes/screening-log.csv`, `issues.csv`. The
folder is template-agnostic; the manuscript uses whatever template the target
venue requires.

## Hard rules

1. Every citation passes verification against a source page before it enters
   the bibliography. Model memory is never a source for a reference, a number,
   or a "paper X showed Y" statement.
2. Every claim about a paper traces to that paper's entry in the literature
   notes. A paper that could not be opened is marked unverified and carries no
   strong claim.
3. No section prose before the author confirms scope, taxonomy and outline
   (the kickoff gate in `plan.md`) and `issues.csv` exists.
4. A survey states what it does not cover, and why. Silent omission is a defect.
5. Claim strength follows evidence strength. "Dominant" and "state of the art"
   need a comparison the survey actually made.
6. Delivered prose contains zero bracketed placeholder tags. Unresolved items
   are fixed, searched, or cut; they are not shipped as `[TODO]`.

The evidence discipline behind rules 1 to 6 is shared with `paper-writer`.
See: references/evidence-and-citations.md

## When to use this skill

- "Write a survey on X." "Plan a review article." "Design the taxonomy for my survey."
- "Continue this survey draft", "turn my reading notes into a related-work survey section set".
- "Add comparison tables and a taxonomy figure to my survey."
- A tutorial or position-style overview paper where organization is the contribution.

## When NOT to use this skill

- The user wants a literature investigation report with research questions
  answered, not a manuscript: use `literature-review-zh` (deep research mode).
- The paper reports new methods or experiments: use `paper-writer`, planning
  with `tech-paper-template`; a benchmark paper uses its benchmark mode.
- Only the Related Work section of another paper is needed: use `paper-writer`.
- The task is an Introduction alone: use `paper-writer`.
- The task is checking an existing bibliography: use `citation-checker`.
- The task is compiling or packaging: use `latex-toolkit`.

## Core procedure

### Phase 0: freeze scope and contribution (before searching widely)

Collect topic, audience, venue and length, time window, and any must-cite
works. Run a light discovery pass (10 to 20 anchor papers, existing surveys
first) through `literature-review-zh` (deep research mode) or direct retrieval. Then write, in `plan.md`:

- the contribution claim, stated against the surveys that already exist;
- research questions the survey will answer;
- an inclusion rule and an exclusion rule a stranger could apply;
- two to four candidate titles.

Scaffold the folder: `python scripts/survey_scaffold.py init --topic "..." --out <dir>`.
See: references/scope-and-taxonomy.md

### Phase 1: taxonomy design

Choose axes before reading deeply; revise as papers arrive. A taxonomy earns
its place when each paper lands in one cell (or is explicitly cross-listed),
the axes answer a reader's question, and the categories are comparable in
grain. Test it with five papers the author knows well before freezing.
See: references/scope-and-taxonomy.md

### Phase 2: gate, then issues

Present the outline, taxonomy, visual plan and open questions. **Stop** until
the author confirms. Tick the gate in `plan.md`, then run
`python scripts/survey_scaffold.py issues --out <dir>` (it refuses while the
gate is unchecked) and `validate` on the result. `issues.csv` is the execution
contract; add or split rows when scope grows, never do untracked work.

### Phase 3: search, screen, take notes

Run the frozen queries through `literature-review-zh` (deep research mode) or the host's retrieval tools.
Log every include and exclude decision with its reason in
`notes/screening-log.csv`. For each kept paper write a note: contribution,
taxonomy cell, evidence, stated limitations, why it will be cited. Add to
the bibliography only after the source page confirms title, authors, year and
venue; hand the finished `.bib` to `citation-checker` for the audit.
See: references/literature-notes.md

### Phase 4: draft section by section

For each writing row: draft from notes only, cite every non-trivial claim,
keep category sections parallel in structure, and compare inside sentences
("A reaches X where B needs Y") rather than listing papers one after another.
Build tables and figures from the notes, not from memory. After each section,
update the row's `Status` and `Verified_Citations`.
See: references/survey-writing.md
See: references/comparison-and-visuals.md

### Phase 5: quality gate

Run `python scripts/survey_check.py --project-dir <dir>` for the mechanical
signals, then walk the gate list in the reference: coverage, balance, recency,
citation hygiene, claims versus evidence, taxonomy consistency, open problems
that follow from the analysis. Fix findings, rebuild with `latex-toolkit`,
and run `paper-polish` on language only after content is settled.
See: references/quality-gate.md

## Output

- Phase 0 to 2: `plan.md` filled, candidate titles, taxonomy, outline, visual plan, questions for the author.
- Phase 3: notes and screening log, the bibliography, count of kept versus screened.
- Phase 4: section text in the author's template, with tables and figures; the updated `issues.csv`.
- Phase 5: a short quality report stating each gate as clear or open, with the
  exact `survey_check.py` numbers. A gate not run is reported as not run.

## Boundaries

- Never fabricate a reference, a result, or a comparison. If evidence is missing, search, ask, or cut.
- Never write a "taxonomy" that is only a list of papers sorted by year or author.
- Do not claim exhaustive coverage. State the search record and its limits.
- Do not reproduce another survey's taxonomy or tables without citing it and adding something.
- The author decides scope, titles, venue and submission. This skill recommends and drafts.
