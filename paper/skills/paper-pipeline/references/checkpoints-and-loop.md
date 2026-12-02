# Checkpoints, review loop, and mid-entry

## Table of contents

1. Integrity checkpoints
2. The two-stage review loop
3. Mid-entry rule
4. Resuming in a fresh session
5. The status file

## 1. Integrity checkpoints

An integrity checkpoint is a check that runs between stages, on the exact text about to
move forward. It exists because a draft that passed an earlier check can change; a check
is evidence about those bytes only. The router names the check and the skill that owns
it; it performs none of them.

| Checkpoint | Runs when | What it covers | Owner |
|---|---|---|---|
| Pre-review | after a complete draft exists, before any simulated or real review | references exist and match their metadata; headline numbers and claims are backed by the supplied evidence; no claim exceeds its support; every sentence about a result is linked to a claim-ledger row and does not exceed that row's verdict | `integrity-audit`, `citation-checker`, `stats-audit` |
| Pre-final | after the last revision, before packaging or submission | every reference in the final draft; every claim that changed during revision; every statistic that moved | the same three, scoped to the changes |

Pass rule: a checkpoint passes when its owners report no open critical or major issue.
If issues remain after three correction rounds, stop and list the unresolved items for
the author; the author's recorded decision on them is the only way past, and unresolved
items are never dropped silently. A passed checkpoint is not a certificate that the
research is correct, only that the named checks found nothing on those bytes.

A pre-final checkpoint compares against the pre-review result: every issue found earlier
must be shown resolved. A previous checkpoint report never replaces a new one, even when
the text looks unchanged; attach the old report as context and run the check again.

## 2. The two-stage review loop

For a paper that will be reviewed, simulate before the real thing and verify after the
revision:

```
complete draft
  -> pre-review checkpoint
  -> review-simulator (first review; frozen concern ledger)
  -> author decides which concerns to act on (rebuttal-writer can help rank them)
  -> revise (paper-writer, paper-writer, paper-polish, paper-polish)
  -> review-simulator in re-review mode (checks the revised draft against the ledger)
  -> pre-final checkpoint
  -> venue-compliance, latex-toolkit, submission
```

Rules for the loop:

- One revision round before the pre-final checkpoint. If the re-review still returns
  major revision, the author chooses between one more targeted round and proceeding
  with the supported claim scope and any material limitations disclosed. The router
  does not loop indefinitely.
- Re-review verifies against the first-round ledger; it is not a fresh review, and it
  does not penalise issues the first round missed.
- A decision-bearing regression found in re-review stops the loop for the author to
  decide: accept the trade-off, fix it, or restore the earlier text.
- Keep declined items and their reasons in the concern ledger. Distinguish established
  limitations, questions that still need verification, and optional follow-up.
  Disclose an established limitation or unresolved evidence gap in the manuscript
  when it changes how readers should interpret or use a claim. Scope the claim to
  the evidence and preserve any required disclosure.
- Simulated decisions are diagnostic. Neither the first review nor the re-review predicts
  what real reviewers will do.

When real reviews arrive instead, the entry is the response branch: `rebuttal-writer`
for per-concern strategy, then `rebuttal-writer`, then the same revision and pre-final
steps.

## 3. Mid-entry rule

A user who arrives mid-project is routed by what they hold, not by a fixed start.

1. Inventory what exists: idea notes, literature, results, draft, bibliography,
   reviews, venue.
2. Place them at the latest stage whose entry gate they satisfy, using the stage table in SKILL.md.
3. Check the prerequisites of that stage and name any missing input and the skill that
   produces it. Offer to backfill; do not force it.
4. Never skip the pre-review checkpoint. A user who brings a finished draft and asks for a
   review starts at the pre-review checkpoint, even if they say a check was done before.
5. Record the entry in the status file: where they entered, what was missing, what the
   author chose.

Common misroutes:

| The user says | Likely need | Why |
|---|---|---|
| "Review my paper" but there is only an outline | `tech-paper-template`, then drafting | there is nothing to review yet |
| "Check my citations" while the paper is unfinished | finish the draft first, then `citation-checker` | citations change with the text |
| "I got reviewer comments" | the response branch | needs per-concern strategy, not "fix what they said" |
| "Write me a paper on X" with no material | `literature-review-zh` (deep research mode) and the idea stage first | text without evidence invents it |
| "Is this ready to submit?" | pre-review checkpoint, `review-simulator`, `venue-compliance` | readiness is several checks, not one |

## 4. Resuming in a fresh session

Long projects outgrow one context. At a stage boundary the status file is the hand-off:
a new session reads it and the files it points to, and continues from the next row. Put
in the status file only facts a new reader cannot recover from the files themselves:
decisions, overrides, declined items, and the checkpoint results. Start a fresh session
at a boundary when the context is long; never mid-stage.

## 5. The status file

`PIPELINE.md` in the paper workspace, from `assets/PIPELINE.template.md`. One row per
stage, updated by the author or on the author's confirmation. It is a log, not a state
machine: nothing advances because of it.
