# Scoring: diagnostic scale, confidence, and status

## Table of contents

1. Three outputs that never mix
2. Dimension status before scores
3. Seven dimensions and anchors
4. Paper-type weights
5. Overall score, coverage, gates
6. Labels
7. Assessment confidence
8. What the numbers are not
9. The calculator

## 1. Three outputs that never mix

Report these separately every time:

1. Scientific Overall Score, 0 to 6, one decimal.
2. Assessment Confidence, 0 to 5, integer. It describes how well founded this
   simulation is, not how good the paper is.
3. Compliance and policy status (format, anonymity, event policy), using the
   `venue-compliance` vocabulary. It never enters the weighted score.

High confidence must not lift a score, and a low score must not raise confidence.
Format, anonymity, and unknown-policy problems are reported in the third output only.
Only a located scientific-validity problem can cap the score.

## 2. Dimension status before scores

| Status | Meaning | Needs a score |
|---|---|---|
| `assessed` | enough material to judge | yes |
| `missing_in_paper` | confirmed that the paper itself lacks necessary content | yes, scored as a defect |
| `unavailable_to_reviewer` | the relevant section or attachment was not supplied, so absence cannot be asserted | no |
| `not_applicable` | genuinely does not apply to this paper, with a stated reason | no |

Unknown is never entered as 0, 3, or an average. A 0 means direct evidence of total
failure on that dimension.

## 3. Seven dimensions and anchors

| Id | Dimension |
|---|---|
| `significance` | importance of the problem and potential value |
| `novelty` | originality and substance of the contribution |
| `soundness` | technical correctness and depth of argument |
| `evidence` | credibility of evidence and evaluation; for theory, proof support and any needed validation |
| `clarity` | expression, organization, understandability |
| `related_work` | coverage of the literature and positioning |
| `reproducibility` | checkability, transparency, necessary disclosure |

Scores use steps of 0.5 only. Each needs a status, at least one evidence location, and
the main reservation. When a half-point is chosen, say why the paper does not reach the
next whole anchor.

| Score | Evidence anchor |
|---:|---|
| 0 | direct evidence the dimension fails entirely; the core work cannot be judged valid |
| 1 | fundamental defects dominate; the core work needs redoing |
| 2 | major defects clearly outweigh strengths; most key claims not established |
| 3 | mixed evidence; main problems that would affect a recommendation |
| 4 | solid and acceptable; remaining problems local and fixable |
| 5 | strong and convincing; only minor or non-decisive limits |
| 6 | rare excellence with no substantive reservations |

Assign each problem to one primary dimension; charge other dimensions only for an
independent consequence, so nothing is penalized twice.

## 4. Paper-type weights

A versioned heuristic of this project, not a model fitted to accepted papers.

| Dimension | theory | model_method | benchmark_resource | application_driven |
|---|---:|---:|---:|---:|
| significance | 0.15 | 0.15 | 0.20 | 0.20 |
| novelty | 0.20 | 0.20 | 0.12 | 0.15 |
| soundness | 0.30 | 0.20 | 0.15 | 0.20 |
| evidence | 0.10 | 0.25 | 0.25 | 0.20 |
| clarity | 0.10 | 0.08 | 0.08 | 0.10 |
| related_work | 0.08 | 0.07 | 0.08 | 0.07 |
| reproducibility | 0.07 | 0.05 | 0.12 | 0.08 |

What matters by type:

- theory: problem statement, assumptions, theorems, proof chain, significance; do not
  demand a large benchmark, but empirical or application claims still need evidence of
  matching strength.
- model_method: design insight, relevant baselines, fair comparison, ablations,
  efficiency; do not treat a fixed improvement size or baseline count as a universal
  bar; judge by task, variance, and claim strength.
- benchmark_resource: community value, data quality, representativeness, quality
  control, evaluation protocol; scale alone is not insight; license and data
  transparency go under reproducibility.
- application_driven: importance of the real problem, domain modeling, external
  validity, failure modes; real-world impact claims need domain evidence.

For a mixed or uncertain type, compute with the two most likely types and report the
range. Never quietly pick the type that gives the higher score.

## 5. Overall score, coverage, gates

```text
Raw      = sum(weight_i * score_i) / sum(weight_i of assessed applicable dimensions)
Coverage = assessed applicable weight / all applicable weight
Final    = round_half_up(min(Raw, every active gate cap), 1)
```

- Coverage 0.80 or more: normal point estimate.
- Coverage 0.60 to below 0.80: `PROVISIONAL` estimate plus a plausible range.
- Coverage below 0.60: Overall is `N/A, insufficient information`.
- If significance, novelty, or soundness is unscored: Overall is `N/A`.
- `not_applicable` leaves the denominator; `unavailable_to_reviewer` stays in the
  denominator but not the numerator.

Scientific gates cap the final score. A gate needs a located piece of evidence and a
resolution condition; without a location it does not trigger. Several gates: take the
lowest cap.

| Gate | Cap | Trigger |
|---|---:|---|
| `FATAL_VALIDITY` | 1.0 | located fatal invalidity in the core theorem, method, or evaluation; main conclusions collapse |
| `UNSUPPORTED_CENTRAL_CLAIM` | 2.0 | the central claim lacks decisive support, and this is not just material that was not supplied |
| `CORE_NOVELTY_UNESTABLISHED` | 2.5 | the core difference from the most related work is not established |
| `DECISIVE_EVIDENCE_MISSING` | 2.5 | the paper itself lacks evidence its central empirical or theoretical claim requires |

Format errors, anonymity risk, and unknown policy are not gates.

## 6. Labels

| Final | Label |
|---:|---|
| 0.0 to 0.4 | Strong Reject |
| 0.5 to 1.4 | Reject |
| 1.5 to 2.4 | Weak Reject |
| 2.5 to 3.4 | Borderline |
| 3.5 to 4.4 | Weak Accept |
| 4.5 to 5.4 | Accept |
| 5.5 to 6.0 | Strong Accept |

The label is a diagnostic recommendation on this project's own scale. It is not a
probability. If the user wants a mapping to a particular venue's scale, give it only
when that venue's scale was supplied, and mark it an estimate.

## 7. Assessment confidence

Sum of three integer components:

| Component | Range | Anchor |
|---|---:|---|
| `material` | 0 to 2 | 0 abstract only or decisive sections missing; 1 main content but key attachments or detail missing; 2 full paper and every decision-relevant material available |
| `verification` | 0 to 2 | 0 no claim-level checking; 1 core claims, tables, equations, or proofs checked internally; 2 decisive claims and comparisons also checked against available outside sources or artifacts |
| `domain_match` | 0 to 1 | 0 no reviewer profile supplied or match unknown; 1 an explicit profile matches the core topic and methods |

Caps: `material` 0 limits confidence to 1; `material` 1 limits it to 3. Without a
supplied reviewer profile do not claim domain expertise (`domain_match` 0). Confidence
0 forces Overall to `N/A`. Give two or three reasons or limits with every confidence
value.

Labels: 0 no confidence, 1 very low, 2 low, 3 medium, 4 high, 5 very high.

## 8. What the numbers are not

- Not an acceptance probability, percentile, or "top X percent".
- Not a real venue score and not a consensus of real reviewers.
- Not calibrated against accept and reject labels. The rubric's source project only had
  positive examples (award-type papers), so it states that these cannot yield an
  acceptance threshold, and that the overall acceptance rate does not imply a default
  Borderline. Judge from the paper's own evidence.
- Deviating from the average of exemplar papers (title style, abstract length, figure
  pattern) is never a deduction by itself; deduct only when a presentation choice
  actually impedes understanding or evidence judgment.

## 9. The calculator

```bash
python scripts/score_calc.py scorecard.json
```

The script validates inputs, aggregates, applies gates and caps, rounds half up, and
maps labels. It refuses a score without an evidence location and a gate without a
location. It does not choose dimension scores; the reviewer does. Input shape is in the
script header and in `assets/sample-scorecard.json`.

Source notes: scale, anchors, statuses, weights, gates, labels, coverage, confidence
arithmetic, and the non-probability stance from Great-AAAI-Writing-Skills
`modules/review-simulator/scoring-rubric.md` and `scoring-calibration.md` (MIT),
generalized beyond one venue. The numbers are that project's heuristic, kept here as
a versioned default.
