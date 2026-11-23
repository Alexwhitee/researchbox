# 目录 / Table of contents

1. Claims
2. Anti-claims and minimum convincing evidence
3. Experiment blocks
4. Placing a block: main, appendix, cut
5. Special checks
6. Baselines and datasets

## 1. Claims

Write down what must be defended before proposing any experiment.

- **Primary claim:** the mechanism-level contribution. At most two primary claims unless the paper
  truly has multiple inseparable ones.
- **Supporting claim:** only if it directly strengthens the main story.
- Each claim must be **falsifiable**: state what observation would weaken it. A claim that no
  result could weaken is a slogan, not a claim; rewrite it.
- Derive the evidence question behind each claim ("does X beat the strongest baseline under the
  same budget?") so each card answers one question.

## 2. Anti-claims and minimum convincing evidence

For each claim add:

- **Anti-claim to rule out**, for example: the gain only comes from more parameters; only from a
  larger search space; only from more training data; the modern component is decoration; the
  baseline was under-tuned.
- **Minimum convincing evidence:** what would make the claim believable to a strong reviewer
  (effect larger than seed spread, same compute budget, same tuning effort, held-out data).

These two fields go into the `claims` list of the cards file and are checked by the validator.

## 3. Experiment blocks

Design the paper around a compact set of blocks and delete those not needed.

1. **Main anchor result:** does the method solve the actual bottleneck?
2. **Novelty isolation:** does the dominant contribution itself matter?
3. **Simplicity check:** can a bigger or more fragmented version be avoided? Usually compare the
   final method with an over-built variant, or with a tempting extra component the paper rejects.
4. **Frontier-necessity check:** if an LLM, VLM, diffusion or RL component is central, compare it
   against the strongest plausible simpler or older alternative. If the method is deliberately not
   frontier, say so and skip this block.
5. **Failure analysis or qualitative diagnosis:** what does the method still miss?

For every kept block specify: claim tested, why the block exists, dataset and split, compared
systems (strongest baselines, ablations, variants only), metrics (decisive first), setup details
(backbone, frozen versus trainable parts, key hyperparameters, training budget, seeds), success
criterion, how to read a negative result, and the table or figure it feeds.

## 4. Placing a block: main, appendix, cut

- **Main paper:** essential to defend the core claims.
- **Appendix:** useful, non-blocking.
- **Cut:** interesting but not worth the paper budget.

Design the main table first, then add only the ablations that defend it.

## 5. Special checks

- A simplicity check compares against a bloated variant or a rejected extra component.
- A frontier-necessity check compares against the strongest simpler alternative, not a weak one.
- Never force a block the proposal does not need.

## 6. Baselines and datasets

- Prefer a few strong baselines over many weak ones (default at most three families). If a
  stronger modern baseline exists, use it instead of padding the list.
- Run every baseline with the same split, training budget and tuning effort as the method; record
  any difference as a confounder on the card.
- Name datasets and splits explicitly; keep the test set untouched by tuning.
- For statistics reporting (seeds, intervals, significance) route to `stats-audit` (paper
  project); the default is three seeds when variance matters and budget allows.
