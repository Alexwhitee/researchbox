# Rehearsal and final gate

## Table of contents

1. Rehearsal versus gate
2. How to rehearse
3. What to look for
4. Hardening list
5. Manual gate
6. Claim audit
7. Author sign-off

## 1. Rehearsal versus gate

| | Rehearsal | Gate |
|---|---|---|
| Question | Will this persuade the reviewer? | Is this sourced, allowed, and civil? |
| Method | Read the draft as each reviewer would, against the paper | Audit each claim against sources and rules |
| Output | Predicted reactions, follow-ups, hardening edits | Pass, blocked, or needs author input |
| Can block posting | No, advisory | Yes |

Rehearsal never approves a draft. After hardening, the draft must still pass
the gate.

## 2. How to rehearse

For each reviewer (and the AC, if an AC note exists), read three things only:
the manuscript, that reviewer's original review and score, and the response
text addressed to them. Do not look at strategy notes, the ledger's strategy
column, or other reviewers' reactions while doing this. If the host supports
independent agents, use one per reviewer with exactly those inputs. Otherwise
run separate, clearly delimited passes in one context and set strategy notes
aside before each pass. Say which mode was used.

Reviews and drafts are confidential. If an external service would receive them,
get the user's agreement first.

## 3. What to look for

Per concern, record `resolved`, `partly`, or `open` with the reason from the
reviewer's point of view. Also check for problems the response itself creates:

- A claim in the response that the paper does not support.
- A concession that leaks into an unrelated claim.
- A concern answered with a different question's answer.
- Two replies that contradict each other.
- A new result that raises more questions than it settles.
- A promise with no manuscript location.

List the two or three follow-up questions each reviewer is most likely to ask,
with a short evidence-anchored answer for each. These feed the discussion
period. Any simulated score movement is labelled simulated and is never entered
as a real score.

## 4. Hardening list

Order edits by effect on the decision: fix open P0 concerns, then contradictions
and overclaims, then wording. Apply the edits in the draft, then rerun the
mechanical check.

## 5. Manual gate

Run after `scripts/check_draft.py` passes. Each line is `pass`, `blocked`, or
`needs author input`.

| Gate | Test |
|---|---|
| Provenance | Every factual sentence traces to the manuscript, a log, the reviews, or the author |
| Results | Every reported number has an output file and matches the setting stated |
| Commitments | Every promise is done, approved by the author, or framed as future work, and has a manuscript location |
| Coverage | Every ledger row is answered, intentionally deferred with a reason, or `needs_input` |
| Venue rules | Format, length, links, new results, supplements, and edits match the confirmed rules |
| Tone | No attack, defensiveness, flattery, score request, or over-apology |
| Anonymity | No identity leaks (names, institutions, repository links, self-revealing citations) where blind review applies |
| Consistency | Replies agree with each other and with the manuscript version submitted |
| Unknowns | No leftover placeholders |

Any `blocked` or `needs author input` means the draft is not ready.

## 6. Claim audit

For borderline sentences keep a short audit row:

| Claim | Type | Excerpt | Source | Status | Fix |
|---|---|---|---|---|---|
| C1 | numeric | "+1.8 F1 on Dataset-B" | `runs/b_seed3.log` | verified | none |
| C2 | promise | "We will add a runtime table" | none | needs location | name the table and section |

Types: numeric, experiment, paper, code, venue, reviewer, promise, tone,
privacy.

## 7. Author sign-off

The script prints every number and every "will" sentence in the draft. Give the
author that list with the source of each. The author confirms each line, then
submits. This skill never submits, posts, or uploads anything.
