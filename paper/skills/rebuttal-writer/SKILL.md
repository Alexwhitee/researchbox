---
name: rebuttal-writer
description: >-
  Plans and drafts the author response to reviews: per-concern strategy from the
  reviewer's mindset, then conference rebuttals fitted to the venue's format and
  length limit, and point-by-point journal response letters. Also triages
  requested experiments against the time window, writes AC summaries and
  discussion-round replies, and gates the draft before posting. Use when the
  user pastes reviewer comments and needs rebuttal strategy, rebuttal text, a
  response letter, a revision cover letter, or a follow-up reply.
license: MIT
metadata:
  stage: respond
---

# Rebuttal Writer

## Overview

This skill has two layers. **Strategy** (`references/rebuttal-guidance.md`)
decides per concern, using conditional persuasion P(Z|X,Y): match the reviewer's
mindset X, recommend a strategy Y, optionally grounded in manuscript evidence and
similar successful historical review and rebuttal pairs. It deliberately stops
before prose. **Execution** (this file) turns a concern ledger into text that
fits the target format, then checks that every claim, number, and promise in that
text is backed by something real.

One rule governs everything: **no sentence in the response may state a result,
a manuscript change, or a number that does not exist yet.** Planned work is
written as planned. Every promised revision names the place in the manuscript
where it will appear.

## When to use

- The user pastes reviewer comments and wants guidance first (reviewer mindset,
  strategy per concern, how to reply to R1.W2, the reviewer ignored the
  rebuttal): read `references/rebuttal-guidance.md`, then return here to draft.
- The user pastes reviews and wants a rebuttal for OpenReview, CMT, a one-page
  PDF, or a global comment.
- The user has an editor decision (major or minor revision) and needs a
  point-by-point response letter or a revision cover letter.
- The user must decide which reviewer-requested experiments are worth running
  in the available time.
- The user needs an AC or meta-reviewer note, a reply to a reviewer follow-up,
  or a stress test of a draft response.

## When NOT to use

- The user wants to improve the manuscript itself: use `paper-writer` or
  `paper-polish`. This skill only drafts text addressed to reviewers or editors.
- The user wants a review of the paper before submission: use
  `review-simulator` (manuscript check mode) or `review-simulator`.
- The user asks for the initial submission cover letter: see the venue and
  journal rules via `venue-compliance`; a revision cover letter is covered here,
  a first-submission one is not.
- The user asks to post or submit anything. This skill never submits.

## Core procedure

### Step 0: Intake

Collect from the user or workspace before drafting; list what is missing and
stop short of paste-ready output until the blockers are filled.

| Needed | Why it blocks |
|---|---|
| Reviews or decision letter, verbatim, with reviewer IDs | Coverage cannot be checked from a summary |
| Manuscript version the reviewers read | Anchors (section, table, line) must match it |
| Response format, length limit, and whether new results, links, or manuscript edits are allowed | Drives the mode and the budget |
| Deadline and available compute or time | Drives experiment triage |
| What has already been run, with logs or numbers | Only these may be reported as done |

Venue rules are runtime facts supplied by the user or fetched from the official
page and confirmed by the user. Never rely on remembered limits. Ask for the
year-specific rule text if it was not provided.

### Step 1: Build the ledger

Split every review into atomic concerns (one request per row), keep original
wording, and link all reviewer IDs that raised the same point. Use the columns
in `assets/ledger-template.csv`. Concern types match the strategy layer (`references/rebuttal-guidance.md`)
(`misunderstanding`, `evidence_gap`, `novelty`, `baseline_fairness`,
`scope_claim`, `writing_clarity`, `theory`, `efficiency`, `other`). If a
strategy output exists, import its types and strategy instead of
re-deriving them.

If several reviewers misread the same passage, record that as a writing defect
in the manuscript, not as reviewer error.

See: references/ledger-and-stances.md

### Step 2: Triage experiments

For each concern that asks for new evidence, decide `must_do`,
`high_value_optional`, `not_recommended`, or `needs_user_decision`, using
decision impact, feasibility in the window, negative-result risk, venue
permission, and space cost. Always name the fallback response when an
experiment is skipped. Number candidates `EXP-001...` and link them from the
ledger.

See: references/experiment-triage.md

### Step 3: Pick the output mode

Choose one mode per venue rule: `per_reviewer`, `unified_limited`,
`pdf_one_page`, `global_comment`, `hybrid`, `markdown_latex`, or
`journal_letter`. Conference modes follow the drafting rules below; the
journal mode follows the letter structure in the journal reference.

See: references/conference-drafting.md and references/journal-response-letter.md

### Step 4: Draft

Order concerns by effect on the central claim, not by reviewer order. Each
response unit does four things in sequence: name the concern fairly, give the
position, give evidence or the approved correction, state the manuscript change
and its location. Compress minor points; spend space on decision-critical ones.

Language: discuss choices in the user's language; write the submission-facing
text in the language the venue requires (English by default). Convert strategy
notes into professional prose, never literal translation.

For the one-page conference format, start from
`assets/one-page-rebuttal-template/rebuttal.tex` only if the user confirms it
matches the target venue; otherwise use the official template.

### Step 5: Optional extras

- **AC or meta-reviewer note**, only if the venue allows global or AC-facing
  text. See: references/ac-summary-and-discussion.md
- **Discussion-round reply**, delta-only, after a reviewer answers. Same file.

### Step 6: Rehearse

Read the draft as each reviewer would, against the manuscript alone, without
the strategy notes in view. Record per concern: resolved, partly, or open, and
what follow-up the reviewer is likely to ask. Rehearsal is advisory and never
approves a draft. See: references/rehearsal-and-gate.md

### Step 7: Gate and sign-off

Run the mechanical check, then the manual gate:

```
python scripts/check_draft.py --ledger ledger.csv --draft response.md --max-words 5000
```

The script verifies ledger coverage, evidence status against wording, banned
phrases, leftover placeholders, and the word budget. The manual gate in
`references/rehearsal-and-gate.md` covers provenance, commitments, anonymity,
venue permission, and tone. Hand the author a sign-off list of every number and
every promise. Only the author posts.

If the package includes LaTeX manuscript and response files, apply the [package consistency audit](references/package-consistency-audit.md) to compare quotations and clean versus marked sources before delivery.

## Output

Deliver, in this order:

1. **Ledger** with evidence status and manuscript-change column filled.
2. **Experiment plan** (`EXP-*` with class and fallback), when relevant.
3. **Response draft** in the chosen mode, with a coverage map from concern ID
   to the paragraph that answers it.
4. **Manuscript change list**: each promised edit, its location, and its state
   (`done` or `planned`).
5. **Open items**: everything still `needs_input` or `[TO VERIFY]`.
6. **Gate report**: script result plus the manual gate verdicts.

A draft containing unresolved placeholders is labeled `NOT READY`, never
`ready to submit`.

## Boundaries

- Never invent experiments, numbers, citations, reviewer positions, or venue
  permissions. Mark gaps `[TO VERIFY]` or `needs_input`.
- Never write "we added", "we ran", or "we have revised" for work that is
  planned. Use "we will" for planned work, and only where the venue allows
  commitments.
- No attacks on reviewers, no flattery aimed at the AC, no score requests, no
  pressure on reviewers to change a score.
- No identity-revealing details or external links unless the venue explicitly
  allows them.
- Simulated reviewer reactions are never recorded as real reviewer scores.
- Reviews and drafts are confidential. Do not send them to an external service
  without telling the user.
- A concern about a research claim is answered at the strength of that claim's verdict in the claim ledger
  from `result-to-claim`: a `partial` claim is never written as "we show", and a `no` claim is not defended.
- Venue and journal conventions change each cycle; where this skill states a
  convention it is general practice unless a source says otherwise, and the
  official instructions always win.
