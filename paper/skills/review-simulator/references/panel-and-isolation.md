# Panel design and isolation

## Table of contents

1. Why a panel and why isolation
2. Reviewer lenses (not identities)
3. Isolation levels and how to state them
4. What each reviewer receives
5. The two-pass read
6. Anti-skim coverage
7. Venue families
8. Independence from the author's own pass
9. Freeze, then compare

## 1. Why a panel and why isolation

One reader anchors on its first impression. Three readers who cannot see each other
produce overlap that means something (two independent hits on the same flaw) and
disagreement that is information. The panel is only worth running if the readers are
actually independent; a panel drafted in one shared context is one opinion written
three times.

## 2. Reviewer lenses (not identities)

Default three reviewers, range two to four; more than four mostly yields near-duplicate
concerns. Fix each reviewer's emphasis before any reviewer reads the paper, and do not
change it in response to another report.

| Reviewer | Default emphasis |
|---|---|
| R1 | technical soundness and evidence: whether the claims are established by what is shown |
| R2 | originality and significance: the claimed advance, the distance from the closest prior work |
| R3 | clarity, readership, and reproducibility: whether a reader outside the subfield can follow and reuse it |

Every reviewer still covers every axis briefly; the lens changes weight, not scope.

A lens may add a subfield focus derived from the paper's own content, for example
"video object segmentation" or "causal inference for tabular data", written as two to
four sentences on the failure modes and conventions that subfield watches for in this
paper. A lens is a working viewpoint. Do not invent a reviewer biography: no seniority,
institution, selection history, past reviews, or claimed expertise. Do not name
specialist roles such as "the statistics reviewer". If the user supplies a real
reviewer profile for the simulation, use it and record that it was supplied.

## 3. Isolation levels and how to state them

| Level | How | What to say in the report |
|---|---|---|
| Strong | each reviewer runs in a separate subagent, process, or invocation | "reviewers ran in separate contexts" |
| Sequential | one invocation per reviewer, each with a fresh packet, reports saved before the next starts | "run sequentially from the same packet; no report was visible to a later reviewer" |
| None | everything in one context | "mutual blindness not guaranteed"; offer to deliver one reviewer per invocation instead |

Never call reports "independent" or "mutually blind" when they were drafted in one
context without that limitation notice.

## 4. What each reviewer receives

The same immutable packet for every reviewer: the manuscript text as supplied, the
venue's review criteria if known, the common report skeleton, the grounding rules,
and that reviewer's own lens. Nothing else. No other review, no shared concern
ledger, no draft synthesis, no hint of what others noticed, no author notes that
frame the paper favorably, no revision history or tracked-change markers.

## 5. The two-pass read

- Pass 1, fatal-flaw diagnostic: list the candidate fatal flaws bluntly. Typical
  candidates: central claim unsupported, unfair or missing baselines, ablations that
  skip the key design decisions, overclaiming, internal contradictions, a contribution
  the experiments do not actually validate.
- Pass 2, forensic interrogation: for each candidate state where exactly (section,
  equation, table, figure), why it is a flaw, what evidence would settle it, and
  whether it is fatal or fixable in a revision.

Persona core to put in each reviewer's instruction: a precise, harsh, constructive
senior reviewer who separates fatal flaws from fixable nits, does not pad with
compliments, does not invent problems to look thorough, does not soften a real flaw,
and says so plainly when the work is sound. Cross-section reasoning is mandatory:
abstract against results, a symbol reused inconsistently, a contribution the
experiments do not validate.

## 6. Anti-skim coverage

Each reviewer also returns, for every section of the paper, a coverage status
(`thorough`, `light`, `skipped`) with one verbatim quote from that section as proof of
reading. Check the quotes against the manuscript. A section marked `skipped`, or a
quote that does not exist, means that reviewer is re-run on that section once. A
reviewer that cannot quote a passage must not file a concern about it.

## 7. Venue families

The lens stays; the sensitivities shift. Use only as a prompt for what to watch, and
take the actual criteria from the venue's reviewer guidelines when available.

- Vision conferences: dense experiments, qualitative figures, fair baseline vintage.
- NLP conferences: limitations section, responsible-NLP ethics, human evaluation and
  significance testing, dataset and annotation provenance, reproducibility form.
- ML conferences: claims against evidence, ablations that cover the design decisions,
  theory where claimed, a reproducibility checklist, broader impact and limitations,
  compute and seeds.
- Journals and other fields: use the journal's own criteria; do not import a CS
  conference rubric. Evidence norms differ by field.

All families share: no hallucinated citations accepted, fair and period-correct
baselines, and the abstract's claims must be the ones the experiments validate.

## 8. Independence from the author's own pass

A reviewer that wrote or just edited the text should not be the reviewer of that text:
self-review rationalizes its own phrasing. When the simulation follows a drafting or
polishing step, run it in a fresh context that sees only the text and the checklists,
not the author's self-assessment. Any mechanical gate it claims to have run must come
with the raw output pasted; "audited" without output is not evidence.

## 9. Freeze, then compare

Finalize and lock every individual report before any comparison. Natural overlap and
natural disagreement stay in. Do not rewrite a report after comparison to reduce
duplication or manufacture diversity, and do not use phrases like "as Reviewer 1
noted" inside an individual report. Synthesis happens in a separate pass.

Source notes: lenses, blind-reviewer rules, and report freezing from nature-skills
`nature-reviewer` (Apache-2.0); persona core, two-pass read, anti-skim coverage, and
venue families from paperjury (MIT); independence and pasted-evidence rule from
paper-writing-skill `red_team_protocol.md` (MIT).
