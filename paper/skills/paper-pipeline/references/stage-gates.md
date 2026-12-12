# Stage gates

## Table of contents

1. How to read a gate
2. Gate details by stage
3. Typical orderings
4. Recording an override

## 1. How to read a gate

An entry gate is the smallest input the next skill needs to produce honest
output. A failed gate means the next skill would have to guess, and guessing
is how fabricated claims enter a manuscript. The router reports the failed gate
and the skill that produces the missing input.

## 2. Gate details by stage

**Idea.** Gate: one paragraph stating the problem and the intended contribution.
If missing, ask for it; there is no upstream skill.

**Literature.** Gate: research questions the author has frozen. If the user only
has a topic, `literature-review-zh` (deep research mode) freezes the questions itself as its first step, so
this gate passes with a topic plus the author's confirmation.

**Plan the paper.** For a `research-idea` handoff, require a checked full recommendation
with `claim_eligible: true` and the selected direction from the author or delegated G1. A pilot design can
inform planning without establishing a result. A technique paper goes to `tech-paper-template`; a
benchmark or evaluation paper goes to `tech-paper-template`.

**Experiments.** Gate: the contract's Claims table, with stable ids `C1`, `C2`. The experiment chain starts at
`experiment-pipeline` and returns a claim ledger with one verdict (`yes`, `partial`, `no`) per claim, checked
against the raw outputs. A missing ledger blocks results prose, including after an override.
Sections that report no new result (background, method, related work) do not
wait for it.

**Survey paper.** Gate: scope and readership. Searching is delegated to
`literature-review-zh` (deep research mode), bibliography auditing to `citation-checker`.

**Introduction.** Gate: the filled thinking template from the planning stage.
Without it, `paper-writer` has no verified claims to organise.

**Other sections.** Gate: the author's own materials (results, method notes,
data). `paper-writer` supplies the rhetorical moves; `paper-writer` drafts
only from supplied or verified material.

**Figures.** Gate: for each figure, the claim it supports. A figure with no claim
is decoration; send the author back to the plan.

**Revision.** Gate: a complete draft. `paper-polish` first locks facts, numbers
and citations, then `paper-polish` edits language against that lock.

**References.** Gate: a `.bib` or reference list. Run before every submission
and after every large edit.

**Statistics.** Gate: the results tables plus how runs, seeds and splits were
produced. Without the protocol, `stats-audit` can only list questions.

**Integrity checkpoint.** Gate: a complete draft and the evidence behind its claims.
`integrity-audit` checks claim and evidence alignment, `citation-checker` the
bibliography, `stats-audit` the reported statistics. Runs before any review and again
after the last revision. Each manuscript sentence about a result is linked to a claim-ledger row (a two-column table of the
manuscript claim id, `C003` style, and the research claim id, `C1` style) and may not be judged above that row's verdict.

**Re-check a revision.** Gate: the frozen first-round ledger, the revised draft, and
ideally the original draft and the response letter. `review-simulator` in re-review mode
derives the decision from item verdicts.

**Pre-submission.** Gate: a complete draft and a named venue. `venue-compliance`
needs the venue; `review-simulator` needs the whole paper to judge it.

**Build and package.** Gate: LaTeX sources. Run `latex-toolkit` before the
compliance check so page counts are measured on the real PDF, then `submission-package`
for the files the venue asks for.

**Talk and poster.** Gate: a final or accepted paper. `presentation-pipeline` picks the tool; every number, equation and
claim on a slide or poster must trace to the paper, and result figures use the author's data only.

**After reviews.** Gate: the reviews and the venue's response rules (length,
format, whether new experiments are allowed). `rebuttal-writer` builds the
per-concern plan; `rebuttal-writer` drafts only from that plan.

## 3. Typical orderings

- Technique paper: idea, literature, plan, experiments, introduction, other sections,
  figures, revision, references, statistics, pre-submission, build, submit.
- Benchmark paper: as above with the benchmark template at the plan stage.
- Survey: scope, literature, survey writing, references, revision, build.
- Reviewed technique paper: draft, pre-review checkpoint, first simulated review,
  revision, re-review, pre-final checkpoint, compliance, build, submit.
- Resubmission: reviews, rebuttal or response, targeted section rewrite,
  revision, re-review, pre-final checkpoint, pre-submission.

## 4. Recording an override

When the author proceeds past a failed gate, write one line to `PIPELINE.md`:
date, stage, the failed gate, and "author override". The line exists so later
stages can tell which inputs were never confirmed.
