# Concern ledger

## Table of contents

1. Concern fields
2. The twelve coverage axes
3. Applicability rule
4. Severity and blocking calibration
5. Evidence anchoring
6. Merge and corroboration
7. Lifecycle
8. Validator

## 1. Concern fields

Every substantive concern is one ledger row. `scripts/ledger_check.py` validates the
shape.

| Field | Meaning |
|---|---|
| `id` | `R1-M1` for a major concern, `R1-m1` for a minor one: reviewer number, case-coded severity, counter. Never change the case after assignment |
| `severity` | `major` or `minor`, by effect on the paper's case, not by tone, effort, or cost |
| `blocking` | `true` only when the current paper cannot establish its central case until this is resolved; only a major can block |
| `axis` | one primary axis from section 2 |
| `claim_pointer` | faithful one-sentence paraphrase of the challenged claim or reporting element; not a quotation unless the exact wording was supplied |
| `evidence_pointer` | section, figure, table, page, or line that was supplied or directly verified; otherwise the literal `location not provided` |
| `evidence_status` | `located`, `location_missing`, or `not_assessable` |
| `evidence_quote` | optional verbatim text the concern rests on; when present it must occur in the manuscript |
| `concern` | what is wrong, grounded in visible evidence |
| `why_it_matters` | effect on the central case, an important inference, or reproducibility (majors) |
| `resolution_test` | the evidence, analysis, clarification, or claim change that would close it |
| `raised_by` | reviewer ids that raised it independently, filled at merge |
| `status` | `open`, `answered`, `closed`, `dropped` (a drop carries `drop_reason`) |

## 2. The twelve coverage axes

An internal checklist for coverage and traceability, not an official taxonomy and not
a persona selector. Apply it inside each reviewer's own context.

| Axis | Check only when applicable |
|---|---|
| `novelty-significance` | the advance is distinguished from prior work and its importance is supported, not asserted |
| `mechanism-evidence` | mechanistic statements rest on discriminating evidence, not a compatible observation |
| `experimental-design` | comparators, controls, replication units, conditions, sampling, and bias controls support the inference |
| `statistical-rigor` | estimands, assumptions, uncertainty, multiplicity, power, and model validation fit the claim |
| `reproducibility` | methods, code, data, versions, seeds, and protocols permit independent scrutiny |
| `clinical-validity` | cohort, endpoint, external validation, calibration, and utility support clinical claims |
| `ethical-governance` | approvals, consent, privacy, dual use, and permissions are reported where required |
| `data-resource-quality` | provenance, documentation, quality control, accessibility, and intended reuse are credible |
| `figures-and-tables` | encodings, labels, denominators, uncertainty, and legends represent the results accurately |
| `writing-clarity` | argument, terminology, and abstract-to-body consistency make the evidence chain followable |
| `claim-moderation` | strength, scope, novelty, and generality do not exceed the supplied evidence |
| `causal-vs-correlative` | association, prediction, mediation, and causation are distinguished by design and evidence |

## 3. Applicability rule

For each axis record one of: `applicable` (the paper makes a claim or shows evidence
that activates the check), `not applicable` (genuinely outside the paper's design), or
`not assessable` (could matter but the supplied material is insufficient). Do not turn
`not assessable` into a presumed flaw; state the assessment boundary instead.

## 4. Severity and blocking calibration

| Class | Use when | Typical resolution |
|---|---|---|
| major, blocking | current evidence cannot establish a central conclusion, or a validity, ethics, or data-integrity problem prevents a credible case | decisive evidence, a corrected design, transparent resolution, or narrowing or removing the unsupported claim |
| major, not blocking | materially weakens inference, novelty, significance, generality, or reproducibility but does not by itself void the central case | substantive analysis, validation, stronger comparison, or meaningful claim moderation |
| minor | localized; does not change the central conclusion | wording, definition, citation, legend, or a localized reporting detail |

Calibration rules:

- A missing detail is major when it prevents evaluating or reproducing a central
  result; minor when the result stays interpretable and the fix is local.
- A figure or statistics issue is not automatically minor: misleading uncertainty,
  denominators, scales, tests, or replicate definitions can be major or blocking.
- A writing issue is major only when ambiguity changes the main claim.
- Never downgrade a core evidence, validity, ethics, or integrity problem to minor
  because it is easy to describe, and never upgrade a local presentation issue to
  sound severe.
- `not assessable` is an evidence status, not a severity. Absent material is not a
  major concern unless the supplied package was expected to contain it and the
  omission is itself verifiable.
- No quota. If a tier has no grounded item, write `None identified from the supplied
  material`. Never invent a concern to balance a report. Omit taste-only copyediting.

## 5. Evidence anchoring

A reviewer that cannot quote or locate the text must not file the concern. A
hallucinated quote is a tell; check quotes against the manuscript. Page, line,
figure, and table numbers appear only when supplied or directly verified. Never
manufacture a location to make a row look complete. Never invent experiments,
controls, citations, figure details, or prior-work distinctions that are not in the
input.

## 6. Merge and corroboration

After the reports are frozen, a separate pass clusters equivalent concerns.

- Cluster only when the section anchor and the substance both match; when unsure, keep
  them separate.
- Label a concern `consensus` only when at least two frozen reports independently raised
  the same underlying concern. Count of raisers never raises severity; it orders
  priority and informs confidence.
- Keep reviewer consensus and forensic audit findings in separate lists.
- Concerns with no resolution test are not dropped silently: either write the test or
  list the concern under dropped with the reason.

## 7. Lifecycle

`open` until the author responds. `answered` once a response or revision exists.
`closed` only after the relevant text is re-read and the resolution test is confirmed
to hold. `dropped` only with a written reason (for example a reviewer misread, or the
concern was already addressed in a quoted passage). Drops are never silent.

## 8. Validator

```bash
python scripts/ledger_check.py ledger.json --manuscript paper.md
```

Checks id format and severity case, blocking only on majors, axis membership, required
pointers and tests, the literal `location not provided` rule, verbatim quote presence,
and that drops carry a reason. Exit 0 clean, 1 violations.

Source notes: field set, axes, applicability rule, calibration, and consensus rule
from nature-skills `nature-reviewer` (Apache-2.0); verbatim quote-verify, one-line
summaries, and never-silent drops from paperjury `ledger-schema.md` and
`review-engine-v3.md` (MIT).
