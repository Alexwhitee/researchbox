---
name: review-simulator
description: >-
  Simulates peer review of a manuscript with two to four mutually blind reviewer
  lenses, an evidence-anchored concern ledger, a separate forensic audit, and a
  diagnostic score kept apart from confidence. Optional journal mode adds editor
  triage, a devil's-advocate seat and a simulated editorial decision; re-review
  checks a revision against the earlier ledger. Never predicts acceptance. Use
  when asked for mock review, editorial triage, manuscript proofreading, a pre-submission
  checklist for argument, language, LaTeX and figures, or re-review of a revision.
license: CC-BY-NC-SA-4.0
metadata:
  stage: review
---

# Review Simulator

## Overview

A real review arrives once and cannot be redone. This skill lets the author meet the
likely objections first: several independent readers each look for what is actually
wrong, every objection is tied to a quotable location, and the results are merged into
a ledger the author can work through. It also states how much the simulation can be
trusted.

Design commitments, each one a guard against a known failure of AI review:

- Independence is real or it is declared absent. Reviewers that cannot be isolated are
  not called independent.
- A concern without a verifiable anchor is not filed. Quotes are checked against the
  manuscript.
- Three outputs stay separate: scientific score, confidence in that score, and
  compliance status.
- Missing material is a boundary, not a flaw. Unknown never becomes a low score.
- The score is a diagnostic. It is not an acceptance probability.

## When to use

- Before submission, to stress-test the central claims and evidence.
- When the user wants a referee-style report, a mock review, or a list of the likely
  major concerns with the evidence behind each.
- When a real review is expected and the user wants to prepare answers (hand-off to
  `rebuttal-writer`).
- When the user asks "is this strong enough" and wants a reasoned score range and
  its limits rather than a verdict.
- When the target is a journal and the user wants an editor's view: triage, journal fit,
  and a simulated accept, minor, major, or reject decision (journal mode).
- When a revised manuscript and its response letter exist and the user wants to know
  whether the earlier concerns were actually resolved (re-review mode).
- When the user wants to know which way the simulator tends to err, using papers whose
  real outcome is known (calibration mode).

## When NOT to use

- The user wants template, anonymity, page-limit, or checklist-form checks. Use
  `venue-compliance`.
- The user has actual reviews and wants a response plan. Use `rebuttal-writer`.
- The user wants a research idea assessed before any paper exists. Use
  `research-idea`.
- The user wants the citations verified. Use `citation-checker`.
- The user wants statistics reporting audited in depth. Use `stats-audit`.
- The user wants text written or rewritten. Use `paper-writer` or `paper-polish`.

## Modes

For a draft check or proofreading request, run the manuscript check and deliver prioritized findings.
When the user requests a simulated reviewer perspective, use the panel procedure below.

| Mode | Use | Depth |
|---|---|---|
| Manuscript check | A quick submission pass for argument, writing details, grammar, LaTeX and figures | [Manuscript checklist](references/pre-submission-reviewer/workflow.md) |
| Journal | editor triage and journal-fit card, a devil's-advocate seat, a decision with reasons | See: references/journal-mode.md |
| Re-review | verify a revision and response letter against the frozen first-round ledger; derive a decision | See: references/re-review.md |
| Calibration | compare simulated verdicts and severities with known real outcomes | See: references/calibration.md |

Report templates for each mode are in `assets/templates/` (peer review report,
editorial decision, author letter, re-review report).

## Core procedure

### Step 1: Preflight

Settle, and write down: what was supplied (full paper, excerpt, appendix, code, data),
what was not, the paper type (`theory`, `model_method`, `benchmark_resource`,
`application_driven`; give two if mixed), the target venue and its review criteria if
they are known, whether the user supplied a reviewer profile, and which isolation level
is achievable. Ask only when a missing answer would change the result. If the material
is partial, the review is bounded and says so.

### Step 2: Fix the panel before reading

Default three reviewers, never more than four. Assign each an emphasis lens, not an
identity. Do not invent seniority, institutions, or credentials.

See: references/panel-and-isolation.md

### Step 3: Run the reviewers blind

Give each reviewer the same immutable packet and nothing else. Run them in separate
contexts when the environment allows; otherwise run them sequentially with saved
reports, or state that mutual blindness is not guaranteed. Each reviewer reads the
whole paper in two passes (fatal-flaw diagnostic, then forensic interrogation), files
concerns with verbatim anchors, reports coverage of every section, and gives one
confidence from 1 to 5.

### Step 4: Freeze, then validate

Lock every report. Put the concerns in a ledger and validate it, including a verbatim
check of each quoted anchor against the manuscript.

```bash
python scripts/ledger_check.py ledger.json --manuscript paper.md
```

Resolve `scripts/` relative to the directory holding this SKILL.md. A concern whose
quote is not in the manuscript is removed or re-anchored, never kept.

See: references/concern-ledger.md

### Step 5: Forensic audit, then synthesis

In a separate pass, audit arithmetic, metric bounds, prose against tables, aggregation
level, provenance and leakage, dispersion anomalies, and whether headline numbers
reproduce. Then merge: a concern is consensus only when two or more frozen reports
raised it independently. Audit findings stay in their own list.

See: references/forensic-audit.md

### Step 6: Score, if a score is wanted

Mark each of the seven dimensions as assessed, missing in the paper, unavailable, or
not applicable, give evidence-backed half-point scores, list any scientific gates with
their locations, and compute with the calculator. Report confidence separately.

```bash
python scripts/score_calc.py scorecard.json
```

See: references/scoring.md

### Step 7: Deliver and hand off

Use the output shapes, with the disclaimer before the score footer. Export the ledger as
numbered weaknesses with concern types for `rebuttal-writer`, and route each accepted
fix to the skill that owns it.

See: references/output-and-handoff.md

### Mode-specific steps

- Journal mode: run editor triage first, add the editor and devil's-advocate seats to
  Step 2, and after Step 5 write the decision as an explanation tied to the ledger, then
  the author letter if wanted. The devil's advocate files findings only and never scores.
- Re-review mode: replace Steps 2 to 6. Reuse the first-round lenses, freeze the checks
  before reading the revision, give each ledger item a verdict anchored in the revised
  text, then read the response letter. Run
  `python scripts/rereview_decision.py verdicts.json --ledger ledger.json --manuscript revised.md`.
  The decision is derived from the verdict table, not from the strength of the letter.
- Calibration mode: keep real verdicts and real reviews away from every seat until the
  simulated reports are frozen; report raw counts with the target-set size.

Once individual reports are frozen, use the [forensic consistency audit](references/forensic-consistency-audit.md) to reconcile numerical and textual claims before synthesis.

## Output

A report with the setup and stated isolation level; one frozen block per reviewer; the
audit findings; the synthesis; the scorecard with Overall Score, Assessment Confidence,
and compliance status as three separate items; rebuttal priorities; and a final
two-line score footer. A one-reviewer quick mode is allowed for excerpts and says it
carries no consensus signal.

## Boundaries

- Never present the result as an acceptance probability, percentile, official score, or
  the view of real reviewers.
- Never invent experiments, controls, citations, figure details, line numbers, or
  prior-work distinctions that are not in the input.
- Never add concerns to fill a quota or balance reviewers; an empty tier says
  "None identified from the supplied material".
- Never turn absent material into a flaw; mark it `not assessable`.
- Never rewrite frozen reports after comparison to reduce overlap or create
  disagreement.
- Never act as the handling editor or declare that the paper fits or does not fit a
  venue as settled fact.
- Never edit the manuscript. Edits that change a scientific claim stay with the
  author.
- Never treat a self-review in the drafting context as independent; fresh context or a
  declared limitation.
- A simulated editorial decision or re-review decision is as diagnostic as the score: it
  is never a prediction of what a real editor will do, and the journal's own published
  criteria replace any default here.
- In re-review, never let a new issue that was already in the original manuscript raise
  the decision (it is `previously_missed`), and never accept a claimed change that the
  revised text does not show.
- Never describe the simulator as calibrated, validated, or accurate on the strength of a
  calibration run beyond the target set that produced it.
