# Section Playbook

> Merged skill. This file was the `SKILL.md` of `section-playbook` before it was merged into `paper-writer`.
> Paths such as scripts/, references/ and assets/ are relative to the `paper-writer` skill root.
> Original trigger: Gives per-section rhetorical-move playbooks and question checklists for Related Work, Method, Experiments, Abstract, Conclusion, Title, and figure and table captions, plus a procedure that turns scattered notes into one paper story and section outline. Use when planning, drafting, or diagnosing a non-Introduction section, asking what a section must answer, checking caption quality, or building a story and outline from existing notes.

## Contents

- Overview
- When to use this skill
- When NOT to use this skill
- Core procedure
- Routing
- Output
- Boundaries


## Overview

The Introduction mode of `paper-writer` covers the Introduction in depth, and `SKILL.md` has a
short content contract for every other section. This skill fills the middle: for
each remaining section it gives the rhetorical moves that strong papers make,
the questions the section must be able to answer, the common faults, and a
self-check. It also gives a short procedure for turning scattered notes into one
story and a section-level outline before any prose is written.

It is a guide, not a ghostwriter. It tells you what each section has to do and
how to tell whether it does it. When prose is to be produced, hand off to the
drafting procedure in `SKILL.md` and keep its evidence discipline: no invented numbers, no
invented citations, no invented mechanisms.

Rules marked **[AAAI-derived]** come from an analysis of AAAI award papers and
the AAAI author kit. They are venue-specific defaults (page budgets, formatting,
anonymity), not universal laws. Check the target venue's current instructions,
or use `venue-compliance`, before applying any of them.

## When to use this skill

- "What should my Related Work / Method / Experiments section do?"
- "Review my Abstract / Conclusion / title / figure caption."
- "How do I organize the Experiments section?" "Is my ablation convincing?"
- "I have notes, drafts, and meeting minutes; what is the paper's story?"
- Planning section budgets and a claims-to-evidence map before drafting.

## When NOT to use this skill

- The user wants the Introduction. Use references/intro-drafter.md.
- The user wants finished section prose from their materials. Use
  the drafting procedure in `SKILL.md`, then return here for the self-check.
- The user wants the logic skeleton of the whole paper at the idea stage. Use
  `tech-paper-template` (benchmark mode for benchmark papers).
- The user wants sentence-level language repair. Use `paper-polish`; to verify
  that an edit changed no number or claim, use `paper-polish`.
- The user wants a scored reviewer-style audit of the whole paper. Use
  `review-simulator` (manuscript check mode) or `review-simulator`.
- The user wants figure design (what to draw, which chart). Use
  `presentation-pipeline` (figure design mode); this skill covers only the caption text.
- The user wants statistics reporting checked. Use `stats-audit`.

## Core procedure

1. **Identify the target.** Which section, which paper type (technique, new
   problem or setting, benchmark or resource, theory, application), which venue.
   If notes exist but no story does, start with the story-to-outline reference.
2. **Load the one reference for that section** (routing table below). Do not
   load the others.
3. **Answer the section's questions** from the author's materials. A question the
   materials cannot answer is a gap to report to the author, not a blank to fill.
4. **Plan or diagnose.** For planning, give the move sequence with a budget. For
   diagnosis, mark each move present, weak, or missing, and name the common fault
   that applies.
5. **Cross-check against the neighbors.** Each section must agree with the
   Introduction's claims and with the sections around it (the consistency checks
   at the end of each reference).
6. **Hand off.** Drafting goes to the drafting procedure in `SKILL.md`; language repair and
   verification of edits go to `paper-polish`.

## Routing

| Task | Reference |
|---|---|
| Notes to one story and a section outline | Details: references/story-to-outline.md |
| Title | Details: references/title.md |
| Abstract | Details: references/abstract.md |
| Related Work | Details: references/related-work.md |
| Method or Design | Details: references/method.md |
| Experiments or Evaluation | Details: references/experiments.md |
| Conclusion and Limitations | Details: references/conclusion.md |
| Figure and table captions | Details: references/captions.md |
| Sentence-level craft and the mechanical self-audit | Details: references/sentence-craft.md |

## Output

For planning: the move sequence for the section, a budget (share of the page
limit), the claims it must carry, and the open questions only the author can
answer. For diagnosis: a table of moves marked present, weak, or missing, the
faults found with the exact sentence, and the smallest fix in the author's
words. Always state which rules are universal and which are
**[AAAI-derived]**.

## Boundaries

- Never invent results, citations, mechanisms, or limitations to satisfy a
  checklist item. Report the gap.
- Checklists are diagnostics. A paper may break a convention on purpose when its
  content calls for it; say so rather than forcing the pattern.
- Venue-specific numbers (page budgets, word counts, caption placement) are
  defaults to be checked against the current call for papers.
- The author owns the story and the claims. This skill proposes framings and
  asks the author to pick one.
