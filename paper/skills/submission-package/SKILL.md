---
name: submission-package
description: >-
  Assembles the non-manuscript parts of a submission from facts the authors
  confirm: AI-use disclosure statement checked against the venue's policy,
  CRediT author contributions, funding and conflict-of-interest statements,
  data, code and ethics statements, and a first-submission cover letter with
  journal form items. Use when the user asks for an AI disclosure, an author
  contribution statement, a funding statement, a cover letter, or a
  data availability statement or a code repository and dataset access audit.
metadata:
  stage: submit
---

# Submission Package

## Overview

A manuscript is rarely rejected for these parts, but a wrong or missing one can
cause a desk return, an integrity query, or a false statement under the authors'
names. This skill drafts each statement from facts the authors confirm, checks
the AI-disclosure statement against what the venue's policy asks for, and flags
every fact it cannot know. It completes `venue-compliance`, which audits format,
anonymity, and checklists and leaves venue disclosure rules as a profile field to
fill; this skill supplies that field and writes the statements.

## When to use

- The user asks for an AI-use or LLM disclosure statement, or whether one is needed.
- The user needs author contributions (CRediT), a funding statement, a conflict-of-interest statement, or an acknowledgements paragraph.
- The user needs data availability, code availability, or ethics wording.
- The user needs a first-submission cover letter, suggested reviewers, keywords, or highlights for a journal.

## When NOT to use

- Format, template, page limit, anonymity scan, or checklist audit. Use `venue-compliance`.
- A response to reviewers or a revision cover note. Use `rebuttal-writer`.
- Checking that references are real. Use `citation-checker`.
- Writing the paper's own text. Use `paper-writer`.
- Checking that results statistics are reported correctly. Use `stats-audit`.

## Core procedure

### Step 1: Establish the venue and what is asked

Name the venue, track, and year, and whether the review is anonymous. Read the
official call for the statements it requires. If the call is not available to the
model, ask for the page or its text. Do not fill a requirement from memory.

### Step 2: Collect confirmed facts

For each statement, list the facts only the authors know (tools used, grant numbers,
approval numbers, who did what, repository links). Ask for them in one batch. A
fact that was not supplied is an open item, never a guess and never a placeholder in
the delivered text.

### Step 3: AI-use disclosure

Run the procedure: build a use ledger, classify each use by what the tool actually
did, decide REQUIRED, NOT REQUIRED, or UNKNOWN against the venue's policy, then
draft one block per placement channel.

See: references/disclosure-procedure.md

Venue rows, each with source and last-verified date, are in
`references/venue-policy-anchors.md`. A venue that is not listed gets no statement
until the author supplies the official policy text.

See: references/venue-policy-anchors.md

### Step 4: Other statements

Draft only the statements the venue asks for.

- Contributions: `references/authorship-and-credit.md`
- Funding, acknowledgements, conflict of interest: `references/funding-and-coi.md`
- Data, code, ethics: `references/availability-and-ethics.md`
- Data and code access, repository selection, identifiers or metadata: [availability audit](references/data-availability/workflow.md)
- Cover letter and journal form items: `references/cover-letter-and-journal-items.md`

### Step 5: Check and hand over

Run the checker on each drafted statement to find leftover slots and missing parts:

```
python scripts/check_statement.py --kind disclosure|credit|funding|availability|cover-letter FILE
```

The checker cannot judge truth; it catches unfilled slots, unknown CRediT roles, and
omitted required parts. Then give the author the statements with a list of what each
rests on, so the author can confirm line by line.

## Output

```text
Submission package for: venue / track / year
Disclosure decision: REQUIRED | NOT REQUIRED | UNKNOWN  (policy source, date)
Statements drafted: [name | placement | rests on which author-confirmed facts]
Open items: [fact the author must supply or confirm]
Checks run: [script result per file]
Policy to re-check: [official page per venue]
```

## Boundaries

- Never invent a policy. Every venue rule carries its source and the date the source file recorded; tell the user to re-check the official page before submitting.
- Never write that a human did something the author did not confirm (reviewed, verified, approved, consented). Responsibility and oversight sentences are drafted only after confirmation.
- Never conceal a use. If the ledger holds a use the venue prohibits, report it instead of drafting around it.
- Never supply a grant number, approval number, ORCID, reviewer name, or repository link the author did not give.
- No AI tool is listed as an author.
- The author signs off on every statement; this skill does not submit anything.
