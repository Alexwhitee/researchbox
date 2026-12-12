---
name: paper-pipeline
description: >-
  Routes an English academic paper project through its lifecycle, from idea
  to rebuttal, by detecting the current stage, naming the one skill that fits,
  and enforcing hand-off gates between stages so evidence, citations, and
  claims stay consistent. Use when the user asks where to start, what comes
  next for the paper, for a full workflow, for 投稿目标未定、选会议、选期刊,
  or is unsure which skill applies.
license: CC-BY-NC-SA-4.0
metadata:
  stage: workflow
---

# Paper Pipeline

## Overview

This is a thin router, not a writer. It decides which skill the paper needs
next, checks that the previous stage left what the next one requires, and
records the decision. It never produces paper content itself. The author
decides when a gate is passed.

## When to use

- The user asks which conference, track or journal fits a CS manuscript and has no fixed target. Use [submission target discovery](references/venue-discovery.md).

- The user has a paper project but does not know which skill to run.
- The user asks for an end-to-end plan, or says "what next".
- The user switches stage (draft finished, reviews arrived) and needs the hand-off.
- The user arrives mid-project with a draft, results, or reviews in hand and needs to be
  placed at the right stage.

## When NOT to use

- The user names a concrete task. Go straight to the matching skill from the
  table below; do not add a routing step.
- The request is about the experiments, a Chinese thesis, or figures and talks rather than this paper's stages:
  use `research-router` to pick the chain.

## Core procedure

For managed projects, require a successful workflow `check` with `{"action":"write"}` before drafting. Pass the returned `evidence_scope` and `writable` together. An invalid scope requires re-audit. Keep blocked observations and untested questions out of established findings.

For continuous research, create the Claims table after a verified G1 handoff without drafting results.
Only enter drafting after `experiment-pipeline` grants writing at G4. Follow the returned claim scope,
check citations, statistics and manuscript links, and return a local editable draft. Do not request
another confirmation or submit it.

1. **Locate the stage.** Ask for nothing the workspace can answer. Look for:
   a draft (`.tex` or `.md`), a `.bib`, reviewer comments, a venue name, results
   files. If the stage is still ambiguous after looking, ask one question:
   "What do you have today: an idea, results, a draft, or reviews?"
2. **Pick the skill** from the stage table. Name exactly one primary skill and
   at most one follow-up.
3. **Check the entry gate** of that stage (table below). If it fails, name the
   missing input and the skill that produces it. Record any change to the requested scope.
   No override can authorize unverified results.
4. **Hand off.** State what the chosen skill needs from the user, then run it.
5. **Keep a trail.** Append one line per decision to `PIPELINE.md` in the paper
   workspace: stage, skill chosen, gate result, override if any. Start it from
   `assets/PIPELINE.template.md`.
6. **Run the checkpoints.** Between stages, name the integrity check due (below) and
   route it. A user arriving mid-project is placed by what they hold, and never skips
   the pre-review checkpoint.

## Stage table

| Stage | Primary skill | Entry gate |
|---|---|---|
| Idea | `research-idea` | a written idea or problem statement |
| Literature | `literature-review-zh` (deep research mode) | frozen research questions |
| Plan the paper | `tech-paper-template` (technical or benchmark mode) | idea judged worth pursuing, results or a results plan exist |
| Experiments | `experiment-pipeline` | the contract's Claims table, with stable ids C1, C2; returns a validated claim ledger, one verdict per claim |
| Survey paper | `survey-paper-writer` | topic, scope, and target readership |
| Introduction | `paper-writer` | filled thinking template |
| Other sections | `paper-writer` | the author's own materials for that section; result claims only for ledger verdict yes or partial |
| Figures | `presentation-pipeline` for design and tool selection. Use `drawio-figures` to reconstruct a reference image | the claim each figure must support |
| Revision | `paper-polish` | a complete draft |
| References | `citation-checker` for citations, bibliography and field-by-field checks | a `.bib` or reference list |
| Statistics | `stats-audit` | results tables and the experimental protocol |
| Integrity checkpoint | `integrity-audit`, `citation-checker`, `stats-audit` | a complete draft, the claim ledger and the sentence-to-claim links |
| Submission target discovery | [submission target discovery mode](references/venue-discovery.md) | title, abstract or draft, and no fixed target |
| Pre-submission | `review-simulator` for manuscript checks or a simulated panel, then `venue-compliance` | a complete draft and a named venue |
| Re-check a revision | `review-simulator` in re-review mode | the first-round concern ledger and the revised draft |
| Data and code availability | `submission-package` (data and code availability mode) | the actual repository, access route and restrictions |
| Build and package | `latex-toolkit`, then `submission-package` | LaTeX sources |
| After reviews | `rebuttal-writer` | the reviews and the venue's response rules |
| Talk and poster | `presentation-pipeline` | a final or accepted paper |

See: references/stage-gates.md

## Checkpoints and the review loop

During internal review, ask which observed or credible counterexample would narrow each central claim and what evidence could discriminate it. For group-meeting feedback, keep each item in the existing revision record as edit manuscript, run a specific experiment, or clarify the explanation. Link affected claims and route new experiments through the existing evidence chain. Use the latest correction entries when reviewing manuscript sentences and the related visual materials.

Two integrity checkpoints bracket the review loop: pre-review (before any simulated or
real review) and pre-final (after the last revision). Each is a set of checks run by the
named skills on the exact text about to move forward; the router names them and records
the result, and the author decides what to do with open issues.

The loop for a paper that will be reviewed: pre-review checkpoint, `review-simulator`,
the author's decision on the concerns, revision, `review-simulator` in re-review mode,
pre-final checkpoint, then compliance and packaging. One revision round per pass; a
decision-bearing regression stops the loop for the author.

See: references/checkpoints-and-loop.md

## Output

The stage you detected, the skill to run next, the gate result, and the one
input the author must supply. Keep it under ten lines.

## Boundaries

- Never skip the reference check before submission: unverified citations are
  the most common avoidable failure.
- Report verified work and open issues. Respect explicit delegation of research decisions.
- Never treat an earlier checkpoint report as a substitute for a new one on changed text.
- Never advance a stage on the strength of a simulated decision; it is diagnostic only.
- Standalone routing keeps a log. Continuous progression belongs to the host and `experiment-pipeline`.
- Venue rules change each cycle; `venue-compliance` states which official source
  to re-check, and this router passes that on.
- Results prose never says more than the claim ledger allows. A claim with verdict `no`, no ledger row, or a
  failed integrity status is not written as a result; a `partial` claim is written only in the ledger's narrower
  wording. A sentence that outruns its row fails the integrity checkpoint and sends the work back to the
  experiment chain or the draft.
- `research-idea` verdicts and `review-simulator` scores are diagnostics about an idea or a draft, never a
  prediction of acceptance.
