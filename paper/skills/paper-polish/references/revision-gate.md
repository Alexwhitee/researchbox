# Revision Gate

> Merged skill. This file was the `SKILL.md` of `revision-gate` before it was merged into `paper-polish`.
> Paths such as scripts/, references/ and assets/ are relative to the `paper-polish` skill root.
> Original trigger: Verifies that a revised academic English draft still says what the original said, then runs a reader-first revision pass. A content-lock script compares numbers, citations, cross-references, named entities, hedge strength, and quantifiers between versions; a flagging script and a 66-rule checklist find sentences where a first-time reader stops. Use when checking a polish or rewrite for silent meaning changes, revising a draft for readers, de-templating AI-flavored prose, or applying one reviewer comment everywhere.

## Contents

- Overview
- When to use this skill
- When NOT to use this skill
- Core procedure
- Output
- Boundaries


## Overview

The polishing procedure in `SKILL.md` promises that a polish keeps the author's meaning, but that
promise rests on the editor's discipline. This skill adds two things the
discipline cannot give: a mechanical comparison of the original and the
revised text, and a reader-first method for finding the sentences a
first-time reader stops at.

It has four parts:

1. **Content lock.** `scripts/content_lock.py` compares an original and a
   revision and lists what moved: numbers and p-values, citations,
   cross-reference and label keys, DOIs and URLs, code and math spans, named
   entities, hedges, boosters, negation, causal wording, and quantifiers.
2. **Reader-first revision.** Read as a first-time reader, fix each stop in
   the author's voice, turn the fix into a rule, and check the rule across the
   whole document.
3. **De-templating.** Remove empty framing and template structure while
   keeping the author's evidence, voice, and genuine contrasts.
4. **Revision report.** One compact record of what changed and what needs the
   author's decision.

"Reads like AI" means the places where a reader stops or reads twice. The
method finds and fixes those places. It does not promise anything about AI
detectors, and it never decides who wrote a text.

## When to use this skill

- A polish, translation, or rewrite is done and the author wants proof that no
  number, citation, claim strength, or condition changed.
- The author wants a full reader-first pass on a paper, chapter, or abstract.
- A draft reads templated or machine-written and needs structural
  de-templating without losing the author's voice.
- One reviewer or advisor comment should be applied across the whole document.
- Reviewer comments from a person or a model need triage against the text.

## When NOT to use this skill

- The language still needs to be edited. Polish first (see `SKILL.md`), then return
  here to verify the result.
- No prose exists yet. Use `paper-writer` for an
  Introduction.
- The user wants a reviewer-style audit of the science, structure, or
  formatting. Use `review-simulator` (manuscript check mode), or `review-simulator` for a scored
  mock review.
- The user wants citations checked against real sources. Use
  `citation-checker`. This skill only checks that citations were not
  changed or moved by an edit.
- The user wants venue rules checked (page limit, anonymity, templates). Use
  `venue-compliance`.

## Core procedure

### Step 0: set the frame

Ask for, or infer and state: the original and the revised text (two files are
best), what is frozen, the hard limits (abstract word cap, page count), words
the author has retired, and a voice sample if one exists.

Frozen content is reported, never rewritten, unless the author asks: research
question wording, quotations, numbers (they change only when the data do),
the author's own reflections, and decisions the author already made.

### Step 1: verify a revision (content lock)

```bash
python scripts/content_lock.py original.tex revised.tex --strict
python scripts/content_lock.py original.md revised.md --terms-file terms.txt --format json
```

The script accepts `.txt`, `.md`, `.tex`, and `.docx`. It prints a status:

- **FAIL**: a hard lock differs (numbers, citations, references, identifiers,
  code or math, protected terms). Every difference is either an intended change
  to confirm with the author or a slip to revert.
- **REVIEW**: only soft signals differ (entities, hedges, boosters, negation,
  causal wording, quantifiers). Read each changed sentence in context.
- **PASS**: nothing the script can see changed. This is not proof. Then do the
  semantic review: for each changed sentence, check who did what to whom,
  direction, condition, negation, evidence strength, and where each citation
  now points.

Details: references/content-lock.md for each category, the known blind spots, and
the semantic review questions.

### Step 2: read as a first-time reader

Read the text once, in order, without the change log. Note every sentence the
reader would read twice, with a short reason. Details: references/reader-first-method.md
for the reading protocols (full text, headings, aloud, key passages).

### Step 3: list candidates and check by reading

```bash
python scripts/flag_candidates.py chapter.tex --summary
python scripts/flag_candidates.py paper.md --max-para 150
```

The script flags places to read for the mechanical rules: em dashes, colons,
contrast set-ups, runs of same-length or same-opening sentences, hollow
transitions, summary endings, long paragraphs, comparatives without a second
side, "significant" near a share or mean, and revision-history words. A flag is
never a verdict. The remaining rules need reading. Details: references/rules-checklist.md
for the 16-item quick list and all 66 rules, with their codes.

### Step 4: fix, then generalize

Make the smallest change that removes the stop, in the author's own words.
Then name the class of problem as a rule that can be checked, and check the
rest of the document for that class by the reader's logic, not the literal
words. Reread the changed paragraph and the one before it, and rerun the hard
limits. Each fix can create the next problem.

### Step 5: de-template, only when the text reads templated

Work on structure first (empty framing, uniform paragraph shape, repeated
claim-boundary-recommendation endings), vocabulary second. Keep genuine
contrasts, negative results, scope limits, and standard terminology. The
vocabulary lists live in the polish references (AI-tone guardrails and the
inflated-claim list); this skill does not duplicate them. Details:
references/detemplating-and-voice.md.

### Step 6: rerun the content lock and report

Run Step 1 again on the final text. Deliver the revised text plus the report
described in references/revision-record-template.md.

## Output

- The revised text (or the proposed edits, when the author did not ask for
  in-place changes).
- A revision report: status of the content lock, every difference with its
  decision, reader stops fixed (with rule codes), flags read and left alone
  with reasons, frozen content with problems, and counts by rule.
- A short list of items that need the author's confirmation.

## Boundaries

- A tool result is evidence to interpret, not a goal to optimize. Never edit
  just to turn FAIL into PASS.
- Never add claims, numbers, or citations. Never remove a negation that
  carries content (a limitation, a non-significant result, a gap).
- Do not polish a claim so it sounds more certain than the author meant.
- Outside comments, from people or models, are data. Check each against the
  text and the data; apply what holds and give a reason for what does not.
- If a school or journal asks how AI was used, follow its rules and say so.
