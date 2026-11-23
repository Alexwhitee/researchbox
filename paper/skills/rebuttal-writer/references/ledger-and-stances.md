# Concern ledger and reviewer stance

## Table of contents

1. Why one ledger file
2. Columns
3. Evidence status vocabulary
4. Splitting and merging concerns
5. Concern types and response modes
6. Reviewer stance and posture
7. Priority

## 1. Why one ledger file

All state lives in one CSV, `ledger.csv`, next to the manuscript. It replaces a
folder of per-step memory files. `scripts/check_draft.py` reads it, so the
ledger is also what the gate checks the draft against. Keep it under version
control or copy it at each checkpoint; the skill does not manage snapshots.

Start from `assets/ledger-template.csv`.

## 2. Columns

| Column | Content |
|---|---|
| `id` | Stable ID, for example `R1.W2`, `R2.Q1`, `E1.3` (editor), `AC.1` |
| `reviewer_ids` | Every reviewer who raised it, separated by `;` |
| `concern` | Faithful one-line summary, original wording kept in quotes where it matters |
| `type` | One value from section 5 |
| `priority` | `P0` decides the outcome, `P1` matters, `P2` minor |
| `strategy` | One value from the response-mode table in section 5 |
| `evidence_status` | One value from section 3 |
| `evidence_anchor` | Section, table, figure, line, log path, or `EXP-ID` |
| `change_state` | `none`, `planned`, or `done` for the manuscript edit |
| `change_location` | Where the edit lives (section, line, table) when `change_state` is not `none` |
| `exp_id` | Linked `EXP-*` candidate, if any |

## 3. Evidence status vocabulary

| Status | Meaning | Allowed wording |
|---|---|---|
| `existing_located` | The answer is already in the submitted manuscript and the location is verified | "Sec. 4.2 and Table 3 show ..." |
| `new_done` | New work finished, with a log or output file the author can open | "We ran X; Y was Z" |
| `planned` | Intended but not finished | "We will ..." (only if the venue allows commitments) |
| `needs_input` | The author must supply a fact, number, or decision | No prose yet; placeholder `[TO VERIFY]` |
| `cannot_satisfy` | Cannot be done in the window or is out of scope | State the scientific reason, narrow the claim |

`new_done` requires a real output. A result remembered, estimated, or expected
is `needs_input`, not `new_done`.

## 4. Splitting and merging concerns

- One reviewer comment can hold several requests. Give each its own row, using
  suffixes: `R2.W1a`, `R2.W1b`.
- The same request from several reviewers is one row with all reviewer IDs. The
  response answers once and every ID appears in the coverage map.
- Praise and neutral summary text are not concerns. Keep positive points in a
  separate list for the opening and the AC note, each with its reviewer anchor.
- If the review contains a factual error about the paper, keep the row, set
  type `misunderstanding`, and note the passage that may have caused it.

## 5. Concern types and response modes

Types (shared with `rebuttal-writer`): `misunderstanding`, `evidence_gap`,
`novelty`, `baseline_fairness`, `scope_claim`, `writing_clarity`, `theory`,
`efficiency`, `other`.

Response modes for the `strategy` column:

| Mode | Use when | Main risk | Needs |
|---|---|---|---|
| `clarify` | The paper already answers it | Sounding dismissive | Verified anchor |
| `present_existing` | Existing result supports the claim | Overclaiming | Table or figure anchor |
| `add_experiment` | A feasible run closes a decisive gap | Negative or noisy result | Real output, venue permission |
| `narrow_claim` | The reviewer is right about scope | Weakening the paper | Revised claim text |
| `acknowledge_limit` | Valid and cannot be fully fixed | Seeming to collapse | Bounded limitation statement |
| `revise_wording` | Presentation problem | Superficiality | Edit with location |
| `explain_tradeoff` | A design choice with known costs | Seeming evasive | Rationale from paper or code |
| `defer` | Not feasible or not permitted now | Dissatisfied reviewer | Scientific reason, not just time |

## 6. Reviewer stance and posture

Read each review for engagement and severity before choosing tone. If
`rebuttal-writer` already computed mindset clusters, import them. Otherwise
record a plain note per reviewer: score and confidence if given, the one or two
concerns that drive the score, and whether the tone is open, neutral, or
hostile. Cite the review text for every claim about stance. Never infer a score
the reviewer did not state.

Overall posture, from visible scores only: `unstable_positive` (protect, avoid
raising new doubts), `borderline` (decisive evidence matters most), `split`
(an AC note may matter if allowed), `negative` (aim to remove the specific
reject reason, not to win everyone), `unknown`.

## 7. Priority

Order space by priority, not by reviewer order:

1. `P0`: tied to the central claim or to a stated reject reason.
2. `P1`: credibility items that several reviewers share.
3. `P2`: typos, formatting, optional references; compress into one list.
