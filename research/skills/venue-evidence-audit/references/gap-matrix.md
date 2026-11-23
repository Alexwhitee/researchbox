# Gap matrix

## Table of contents

1. Papers table
2. Gap matrix columns
3. Prioritization rules
4. Reading the sample
5. After the matrix

## 1. Papers table

`assets/reviewed-papers.csv`: one row per paper reviewed.

| Column | Meaning |
|---|---|
| `paper_id` | short id, for example P01 |
| `title` | paper title |
| `venue_year` | venue and year |
| `source` | link or identifier |
| `search_date` | date of the search, ISO format |
| `relevance` | HIGH, MEDIUM or LOW |
| `chosen_because` | same task, same method class, same venue, recency, and so on |
| `read_scope` | `full-text`, `abstract-only` or `partial` |

At least five rows are needed. The date and the sources are recorded so the sample can be judged stale later.

## 2. Gap matrix columns

`assets/evidence-gap-matrix.csv`: one row per evidence type.

| Column | Values |
|---|---|
| `evidence_type` | for example additional dataset, stronger baseline, seed variance, ablation of module M, robustness to shift, efficiency, qualitative analysis |
| `claim_ids` | claims it bears on, separated by `;` (empty means none) |
| `current_status` | COMPLETE, PARTIAL, MISSING |
| `venue_commonality` | HIGH, MEDIUM, LOW: how many sampled papers have it |
| `claim_relevance` | HIGH, MEDIUM, LOW: how much it bears on the project's claims |
| `reviewer_risk` | HIGH, MEDIUM, LOW: how likely its absence draws an objection |
| `expected_information_gain` | HIGH, MEDIUM, LOW |
| `estimated_cost` | HIGH, MEDIUM, LOW (compute, time, data) |
| `recommendation` | P1, P2, P3, SKIP |
| `reason` | one sentence |

## 3. Prioritization rules

- **P1**: the default execution recommendation for a gap that matters: high claim relevance, or high reviewer risk
  together with a cost the project can bear. Still needs an approved plan card and a budget.
- **P2**: conditional on return and budget; do it if P1 is done and time remains.
- **P3**: low priority; write down and move on.
- **SKIP**: not worth doing.
- Claim relevance dominates venue commonality. A gap with LOW claim relevance and empty `claim_ids` is P3 or
  SKIP regardless of how common it is at the venue.
- A gap that is COMPLETE needs no action: recommend SKIP with reason "already covered".
- Do not add a gap row with no reason. If cost is HIGH and information gain LOW, it is P3 or SKIP.

The validator enforces: P1 needs claim relevance HIGH or reviewer risk HIGH; LOW claim relevance forces P3 or
SKIP; COMPLETE forces SKIP; every row has a reason.

## 4. Reading the sample

- Look for what at least a third of the sample does that your project does not, and for what none of them do
  that you were about to add.
- A baseline that all sampled papers include, and that you do not, is usually the highest reviewer risk.
- If the sample disagrees, say so and do not average it into a false norm.
- Say what the sample cannot show (appendix tables, rebuttal outcomes).

## 5. After the matrix

Positioning concerns found during reading (for example "three sampled papers claim the same contribution")
go into a short risks list. They are not acted on here: reframing is a decision for the author and
`tech-paper-template`. P1 and chosen P2 rows become proposed cards for `experiment-plan`.
