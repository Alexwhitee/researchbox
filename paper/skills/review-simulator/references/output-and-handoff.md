# Output shapes and hand-off

## Table of contents

1. Full output
2. Per-reviewer block
3. Concern blocks
4. Synthesis block
5. Score footer
6. Hand-off to rebuttal guidance
7. Hand-off to revision
8. Quick mode

## 1. Full output

Sections in this order:

1. Simulation notice and review setup
2. Reviewer 1, Reviewer 2, Reviewer 3 (frozen, independent)
3. Forensic consistency findings (audit pass)
4. Cross-review synthesis (post-review; not shown to reviewers)
5. Scorecard, Overall Score, Assessment Confidence, compliance status
6. Questions for the authors and rebuttal priorities
7. Unsupported or not-assessable items
8. Score footer (last two non-empty lines)

Put the disclaimer early, never after the footer:

> Diagnostic simulation. Not an official venue score, not an acceptance probability,
> not a consensus of real reviewers.

Review setup lists: input scope; assessment boundary; paper type and how it was
decided; materials supplied and materials not supplied; the venue's review criteria if
known and their source; the isolation level actually achieved; external verification
performed, partial, or none; any reviewer profile the user supplied.

## 2. Per-reviewer block

```text
Reviewer N (lens: <emphasis>)
Overall assessment:    <few sentences, plain>
Who would care and why: <readership>
Major strengths:       <specific, located>
Major concerns:        <blocks below, or "None identified from the supplied material">
Minor comments:        <blocks below, or "None identified from the supplied material">
Blocking roll-up:      <IDs of blocking majors; no repeated prose>
Against the criteria:  <originality, significance, soundness, clarity, readership>
Posture:               e.g. supportive if technical concerns are resolved |
                       promising but the significance case is underdeveloped |
                       currently not established from the provided evidence
```

The posture is reviewer-like, not an editorial decision. Do not state that the paper
does or does not belong in a given venue as settled fact. Phrase problems
constructively ("The paper does not yet establish ...") and keep the sharpness in the
content, not the tone.

## 3. Concern blocks

Major:

```text
R1-M1 [claim-moderation]
Severity: Major   Blocking: Yes | No
Claim pointer:    <faithful paraphrase>
Evidence pointer: <section / figure / table, or "location not provided">
Concern:          <evidence-grounded critique>
Why it matters:   <effect on the central case>
Resolution test:  <evidence, analysis, clarification, or claim change that closes it>
```

Minor:

```text
R1-m1 [writing-clarity]
Severity: Minor
Affected element: <claim or reporting element>
Evidence pointer: <...>
Issue:            <localized problem>
Required correction: <specific fix>
```

## 4. Synthesis block

```text
Consensus strengths
Consensus blocking concerns        (raised independently by two or more frozen reports)
Other consensus major concerns
Where emphasis or judgment differs between reviewers
Forensic consistency findings      (audit findings, kept separate from consensus)
Minor revision checklist
Significance and readership readout
Most important issues to resolve first
```

## 5. Score footer

The last two non-empty lines of the output, matching the scorecard exactly:

```text
Final Overall Score: 3.4 / 6.0 - Borderline        (or: N/A - Insufficient information)
Assessment Confidence: 2 / 5 - Low
```

Nothing follows the footer: no disclaimer, summary, or divider.

## 6. Hand-off to rebuttal guidance

When the user will answer real reviews later, or wants to rehearse, export the ledger
as the numbered weaknesses that `rebuttal-writer` consumes, so that skill does not
have to re-derive them. Use `R<n>.W<k>` for concerns and `R<n>.Q<k>` for author
questions, with one line each, and add the concern type that skill uses.

```text
| ID    | Type             | One-line summary                              | Can a rebuttal fix it? | Evidence needed |
| R1.W1 | scope_claim      | "All benchmarks" claim rests on one dataset   | partially              | other benchmarks or a narrower claim |
| R2.W1 | evidence_gap     | No variance across seeds                      | fully                  | per-seed results already available? |
| R1.Q1 | misunderstanding | Is Table 2 test or validation?                | fully                  | pointer to Sec 4.1 |
```

Axis to concern-type mapping:

| Ledger axis | Concern type |
|---|---|
| `novelty-significance` | `novelty` |
| `experimental-design`, `mechanism-evidence`, `causal-vs-correlative` | `evidence_gap`, or `baseline_fairness` when the issue is comparator fairness |
| `statistical-rigor`, `reproducibility`, `data-resource-quality` | `evidence_gap` |
| `claim-moderation` | `scope_claim` |
| `writing-clarity`, `figures-and-tables` | `writing_clarity` |
| `ethical-governance`, `clinical-validity` | `other` |
| a theoretical gap in any axis | `theory` |
| compute or scaling cost | `efficiency` |

Rebuttal priorities: rank by blocking first, then by consensus count, then by whether
a rebuttal can change the outcome. Mark each item `fully`, `partially`, or `unlikely`
addressable, and state what evidence it needs. Do not invent that evidence. Never
write the rebuttal text itself here; hand the table to `rebuttal-writer`.

Do not present the simulated score as a prediction of a real reviewer's score. Real
reviewers' mindsets are read from their actual text in `rebuttal-writer`.

## 7. Hand-off to revision

For each open concern the author chooses to act on, the resolution test is the
acceptance criterion for the edit: after the change, re-read the relevant text and
confirm the test holds before marking the concern `closed`. Route the edits to
`paper-writer` or `paper-polish` for prose, `presentation-pipeline` (figure design mode) for figures,
`citation-checker` for citations, `stats-audit` for statistical reporting, and
`venue-compliance` for the compliance status. Edits that change a scientific claim
belong to the author; flag them, do not apply them silently.

## 8. Quick mode

For a short excerpt or a fast pass: one reviewer, no scorecard, no synthesis. Output
the concern blocks plus an explicit assessment boundary, and say that a single
reviewer carries no independence guarantee and no consensus signal.

Source notes: reviewer and synthesis anatomy from nature-skills `nature-reviewer`
`report-structure.md` (Apache-2.0); footer rule, summary for the area chair, questions,
and rebuttal-priority table from Great-AAAI-Writing-Skills
`modules/review-simulator/review-template.md` (MIT). The concern-type mapping is
original to this project and keyed to `rebuttal-writer`.
