# 目录 / Table of contents

1. What a card is
2. Fields
3. Completion contract
4. Status lifecycle and approval
5. Evidence label
6. Seed protocol and budget
7. Common mistakes

## 1. What a card is

One card is one experiment family that answers one evidence question for one claim. It is written
**before** the run so a result cannot quietly redefine what counted as success. Cards live in
`experiment_cards.json` (`assets/experiment-cards.template.json`; a commented YAML version is
`assets/experiment-cards.template.yaml`). The file has `claims` (id, statement, primary,
minimum_convincing_evidence, anti_claim), an optional `budget` (`gpu_hours` total), and `cards`.

## 2. Fields

All of these are required (the validator checks presence, and non-emptiness where it matters):

| Field | Meaning |
|---|---|
| `id` | `E0001` style, unique |
| `status` | draft, approved, running, completed, failed, audited |
| `claim_id` | which declared claim this card tests |
| `priority` | P0 to P3 (see the priorities reference) |
| `mode` | full_evaluation, ablation, diagnostic, cheap_evaluation, debug |
| `evidence_label` | FORMAL_CLAIM_EVIDENCE or PRELIMINARY_NON_PAPER |
| `purpose` | why this is the direct test |
| `hypothesis` | falsifiable expected relationship |
| `changed_variables` | exactly what differs between compared conditions |
| `controlled_variables` | what is held fixed |
| `datasets`, `baselines`, `metrics` | decisive metric first |
| `seed_protocol` | `seeds` list, or `n_seeds`, or `na_reason` |
| `possible_confounders` | tuning budget gaps, parameter count, data differences |
| `dependencies` | card ids that must be completed first |
| `budget` | `gpu_hours` number (0 for CPU-only), optionally api_cost, wall_hours |
| `expected_supporting_result` | predeclared pattern or threshold |
| `falsifying_result` | predeclared weakening pattern |
| `expected_information_gain` | which uncertainty this resolves |
| `stop_condition` | when this experiment family stops |
| `completion_contract` | see below |
| `approval` | `approved_by`, `approved_at` |
| `unlock_condition` | ablation cards only: the result that unlocks them |

## 3. Completion contract

`minimum_required_checks` (list), `acceptance_condition`, `rejection_condition`. The experiment
stops once the evidence question is decided. More runs need a named unresolved evidence gap, the
information they would add, and the cost; "more completeness" alone is not a valid reason.

## 4. Status lifecycle and approval

`draft -> approved -> running -> completed | failed -> audited`. A card may be marked approved
only when it names an approver and a date and has a real stop condition, acceptance condition,
rejection condition, expected supporting result and falsifying result (not TBD or a blank).
Standalone approvals name the author. Managed plans keep draft cards. The execution snapshot records
the decision id, real source (human or delegated), time, protocol digest, budget and batch identity.
Use a new id for a supplement. A plan-level runnable summary alone cannot authorize execution.

## 5. Evidence label

- `FORMAL_CLAIM_EVIDENCE`: a full evaluation under the declared protocol; can support a claim.
- `PRELIMINARY_NON_PAPER`: cheap evaluation, debug, diagnostic runs; can guide decisions but never
  appear as paper evidence. The validator rejects cheap or debug cards labelled formal.

## 6. Seed protocol and budget

Give the seeds (or number of seeds) for every formal card; explain with `na_reason` for
deterministic procedures. Budgets are numbers so the plan can be totalled against the declared
budget; unnumbered budgets draw a warning.

## 7. Common mistakes

- Writing the success criterion after seeing the result.
- One card covering several hypotheses; split it.
- No changed-variable list, so an ablation changes two things at once.
- A baseline given a smaller tuning budget than the method, not recorded as a confounder.
- Approving a card with a stop condition like "when done".
