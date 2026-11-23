---
name: stats-audit
description: >-
  Audits statistical reporting in a manuscript: what n counts, replication,
  what error bars and plus-minus values mean, test choice, multiple
  comparisons, effect sizes, and figure and table statistics. Adds checks for
  ML and CS papers: seeds, run counts, variance, benchmark significance,
  test-set reuse, tuning budget parity. Use when the user asks to 'check the
  statistics', 'are the error bars right', 'is this improvement significant',
  'write the statistical analysis section', or a reviewer questions rigor.
license: CC-BY-NC-SA-4.0
metadata:
  stage: review
---

# Stats Audit

## Overview

Reviewers reject results they cannot interpret: an `n` that is not the
independent unit, error bars with no definition, a one-point gain on a single
seed called state of the art. This skill checks whether the reported
statistics are transparent, matched to the design, and strong enough for the
claims. It audits reporting and logic; it is not a replacement for a
statistician and does not run new analyses unless the author supplies data and
asks.

CS and AI papers are the default audience: stochastic training, benchmark
leaderboards, tuned baselines. Experimental-science designs (animals,
patients, cultures, batches) are handled in the same procedure through the
same independent-unit question.

## When to use

- Auditing the experiments section, a results table, or a figure legend.
- Drafting or tightening a statistical analysis paragraph or reproducibility
  statement.
- Preparing the reply to a reviewer comment about significance, variance,
  baselines or fairness.
- Deciding whether a reported gain supports the sentence written about it.

## When NOT to use

- Designing the experiment suite and research questions for a benchmark paper.
  Use `tech-paper-template`.
- Choosing chart types and styling. Use `presentation-pipeline` (figure design mode); this skill only
  checks what a figure statistically states.
- Whole-paper simulated review with scores. Use `review-simulator`; this skill
  supplies its statistics lens.
- Prose polish of an already correct analysis paragraph. Use `paper-polish`.

## Core procedure

1. **Scope the input.** Note what was supplied (methods text, results,
   legends, tables, reviewer comment) and what was not. State what cannot be
   assessed. Do not guess the missing parts.
2. **Read the design.** Groups, conditions, datasets, splits, seeds,
   endpoints, pairing or blocking, repeated measures, exclusions, tuning
   protocol.
3. **Fix the unit of analysis.** What is `n`: independent runs, seeds,
   datasets, subjects, batches, or samples within them? Separate independent
   replicates from sub-measurements.
   See: references/design-and-unit.md.
4. **Map each claim to evidence.** For every comparative or quantitative
   claim, record the comparison, the estimate, its uncertainty, the test or
   decision rule, and the multiplicity family.
5. **Run the failure-mode sweep.** Pseudoreplication, uncorrected
   multiplicity, difference-in-significance, ignored pairing, single-run
   claims, leakage, unequal tuning, selective reporting.
   See: references/failure-modes.md.
6. **Run the ML and CS checks** when the paper reports model performance.
   See: references/ml-reporting.md.
7. **Check figure and table statistics.** Every error bar, star, box and
   shaded band is defined, `n` is stated per panel, and bold marks mean
   something.
   See: references/figures-and-tables.md.
8. **Write the output.** Severity-labelled findings, a ready-to-paste
   revision grounded only in supplied facts, and a short list of questions
   for the author.
   See: references/templates.md.

For a flagship Nature Article, use the [journal-specific statistics checklist](references/nature-article-requirements.md) and confirm the applicable requirements against current official instructions.

## Output

```text
Statistics audit
Scope: <what was reviewed> | Not assessable: <what is missing>
Design readout: <groups, unit, seeds/runs, tuning protocol>

Findings
[P0|P1|P2] <issue>
  Evidence: <quoted or located text>
  Why it matters: <one sentence>
  Fix: <concrete change, or the experiment that would settle it>

Ready-to-paste text
<revised statistical analysis, caption or sentence; blanks marked AUTHOR_INPUT_NEEDED>

Author input needed
- <short factual questions>

Reviewer-risk note
<what a skeptical reviewer will still ask>
```

Severity: **P0** can invalidate a central claim (wrong unit, ignored
dependence, single-seed headline gain, leakage, unfair tuning). **P1** weakens
credibility (undefined error bars, missing `n`, no uncertainty on the key
comparison, overstated wording). **P2** is clarity.

## Boundaries

- Never invent numbers: p values, sample sizes, seeds, intervals, software
  versions, correction methods, preregistration, or exclusion rules. Mark the
  gap `AUTHOR_INPUT_NEEDED`.
- Do not recommend a test as final while the unit or design is unclear.
- Do not call a result significant, or claim a mechanism, that the design
  cannot support. Rewrite stronger claims down to what the evidence says.
- Do not accuse; state the risk and the fix. Prefer "not assessable from the
  supplied material" over a guess.
- A venue's own checklist or reporting form overrides this skill; name the
  source used. Clinical or regulatory statistics need the protocol and are out
  of scope here.
- Run new analyses only when the author supplies the data and asks.
