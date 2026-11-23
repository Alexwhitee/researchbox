# Experiments and Evaluation: where the paper earns its claims

## Table of contents

1. Job of the section
2. The six moves
3. How mature is the evaluation
4. Structure and budget
5. Expectations by paper type
6. Writing a result paragraph
7. Tables
8. Hyperparameters and reproducibility
9. Anti-patterns
10. Questions the section must answer
11. Self-check

## 1. Job of the section

The evaluation turns the Introduction's claims into evidence. A common weakness in
drafts is the head-to-head comparison alone; adding the other moves is what turns a
lab notebook into a paper. Each claim made in the Introduction needs a place here
that could refute it. If a comparison does not support a claim, either the claim or
the experiment must change. Statistics reporting is checked by `stats-audit`.

## 2. The six moves

1. **Setup anchoring.** Datasets, baselines, and metrics in compact labeled blocks,
   one paragraph each. Just enough for reproducibility; hardware and version
   detail goes to a short block or the appendix.
2. **Head-to-head comparison.** The proposed method against NAMED baselines (not
   "prior work" or "state of the art"), on the metrics defined in the setup. This
   is the core evidence.
3. **Deep dive (disaggregation).** Break results down by meaningful dimensions
   (difficulty, data characteristics, region, user type) to show who benefits and
   when. Showing where the method helps least strengthens trust.
4. **Takeaway synthesis.** After each experiment cluster, an explicit takeaway that
   states the implication and ties back to a design claim or contribution. It is
   how the author controls the reader's interpretation. Test: is it understandable
   without reading the detailed results?
5. **Ablation and sensitivity.** Remove or vary components to show which design
   choices matter, and answer "is the design over-engineered?". If an ablation
   variant beats the full system, acknowledge and explain it; reviewers find it.
6. **Robustness and generalization.** Conditions outside the training set (new data,
   new contexts), plus computational overhead if relevant.

Not every paper needs every move at full length; the claims decide.

## 3. How mature is the evaluation

| Level | Description | What is missing |
|---|---|---|
| 1 | Lab notebook: results without interpretation | Interpretation |
| 2 | Technical report: comprehensive but unfocused | Claim structure |
| 3 | Paper: results organized by research questions or claims | Takeaways |
| 4 | Narrative: labeled paragraphs, takeaways, claim-first headings | (target) |

Write comprehensively first, then compress with takeaways.

**Split rule.** If one section answers two different questions (does the system work
correctly; does it improve a downstream result) and the subsections share no
baselines or metrics, split it into two sections.

## 4. Structure and budget

Typical shape:

```
Experiments
  Setup: datasets, baselines, metrics, implementation details
  Main results: the comparison table, each paragraph interpreted
  Ablation: one row per claimed component, full model first
  Analysis: visualization, case study, sensitivity, limitations
```

**[AAAI-derived]** Roughly 2 to 3 pages in a conference paper: setup about 0.6,
main results about 1, ablation about 0.6, analysis about 0.4. Scale to the event's
page limit.

## 5. Expectations by paper type

- **Technique / model (heaviest)**: several datasets or benchmarks, a comparison
  against several baselines (classic and recent), an ablation with a row per
  module, and at least one qualitative result.
- **Theory / algorithm (lightest)**: toy-domain validation of the predicted
  behavior and one or two classic benchmarks as proof of concept. A modest section
  title (Experiments, Case Study) is fine.
- **Benchmark / resource**: broad coverage of baselines across methodological
  families, data statistics as core content, and insight analysis of why some
  baselines fail. See `tech-paper-template`.
- **Application-driven**: domain metrics alongside standard ones, real-world data
  and not only public benchmarks, three to five case studies showing success and
  failure modes, and comparison with domain-expert judgment where relevant.

## 6. Writing a result paragraph

Four elements: **setup** (which setting), **result** (what was observed),
**comparison** (against whom, by how much), **interpretation** (why, without
speculating beyond the evidence). Example shape: "Table 1 reports the main results
on D. M achieves X, outperforming the strongest baseline B by Y. We attribute this
gain to component C, which models Z explicitly."

Keep observation and inference distinct ("we observe" against "this suggests").
Describe first, then interpret.

| Weak | Better |
|---|---|
| "As shown in Table 1" with no reading | Say what the number is, against whom, by how much |
| "Our method achieves state-of-the-art performance" | A specific number, the strongest named competitor, the margin |
| "This demonstrates the effectiveness of our approach" | Which component produced which effect |
| Best result only, no variance | Add a standard deviation or the statistics of repeated runs |

## 7. Tables

- Right-align numbers; put the best result in bold and the second best underlined
  (and say so in the caption); mark metric direction with arrows.
- Ablation table: start from the full model, remove one component per row, and add
  a delta column; add rows for components that interact.
- Baselines are described precisely enough for the reader to know what they are.
- **[AAAI-derived]** Use `booktabs`; no `\resizebox`; no `\tiny`; type size 10 pt,
  9 pt if necessary and not smaller; the caption sits below a table in this
  style (check the current author kit); an `\setlength{\tabcolsep}` adjustment is
  acceptable; if a table does not fit one column, use a spanning table and then
  split it.
- Caption text: see references/captions.md.

## 8. Hyperparameters and reproducibility

Report: hardware and memory; framework and versions; optimizer, learning rate,
weight decay; batch size and epochs or iterations; random seeds (the same for all
compared runs); preprocessing (resize, normalization, augmentation); for every
baseline whether it was reproduced or the original authors' numbers were used;
the search range and the selection rule for hyperparameters. Fairness: all
baselines get the same augmentation, pretraining, and evaluation protocol.

**[AAAI-derived]** When the event requires a reproducibility checklist, every
applicable item needs locatable evidence in the paper (search ranges, compute used,
metric definitions, variance or a significance test). Check the current checklist
with `venue-compliance`.

## 9. Anti-patterns

1. Results listed as numbers in prose that a table already shows; prose should
   interpret the pattern.
2. A setup section bloated with hardware and version detail.
3. A baseline called "prior work" or "SOTA".
4. A claim in the Introduction with no experiment, or an experiment that supports
   no claim.
5. Hiding an ablation variant that beats the full model.
6. Text that contradicts the tables or figures (wrong ranges, wrong baselines).
7. Comparisons won by construction (an unequal budget, tuned against untuned).
8. Reporting only the best run.
9. Figures never discussed in the text.

## 10. Questions the section must answer

1. For every Introduction claim: which experiment tests it and what would refute
   it?
2. Which baselines, why those, and are they equally tuned?
3. Why these metrics for these claims?
4. Where does the method help most, and least?
5. Which components matter (ablation), and does anything contradict the story?
6. Does it hold beyond the main setting, and at what cost?
7. What does each experiment cluster teach (takeaway)?

## 11. Self-check

- Setup has datasets, baselines, metrics, implementation details.
- Every claim maps to a subsection; two different claim types are in separate
  sections.
- All baselines named and described; metrics defined and justified.
- Each result paragraph has setup, result, comparison, interpretation.
- Takeaways close each cluster and tie to a contribution.
- Ablation covers every claimed component; surprises are explained.
- Variance or repeated runs reported; hyperparameters and seeds given.
- Text matches tables and figures exactly.
- Every experiment claim traces to a table row; every Introduction claim has an
  experiment.
- **[AAAI-derived]** Table and figure formatting and bitmap resolution (300 dpi or
  higher, readable in grayscale, text in figures at 9 pt or larger) follow the
  author kit.
