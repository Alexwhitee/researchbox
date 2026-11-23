# Captions: figures and tables that stand alone

## Table of contents

1. Why captions matter
2. Core principles
3. Figure caption: three sentences
4. Table caption: three sentences
5. Figure against table
6. Figure caption templates
7. Table caption templates
8. Common faults and rewrites
9. Length and what belongs in a caption
10. Self-check

## 1. Why captions matter

A reviewer's usual path is Title, Abstract, the first figure, and the main results
table, often before any body text. A caption that says only "Overview of our
method." gives them nothing. This reference covers the text of captions. For what to
draw and which chart to use, see `presentation-pipeline` (figure design mode).

The templates below are derived from AAAI award papers and the AAAI author kit
**[AAAI-derived]**; the principles (self-contained, load the first sentence) are
general. Caption placement, type size, and citation habits are venue-specific: some
venues put table captions above the table, and many allow citations in captions.

## 2. Core principles

**Self-contained.** From the caption and the figure or table alone, a reader should
roughly understand what it shows and the key finding.

| Not self-contained | Self-contained |
|---|---|
| "Overview of our proposed method." | "NAME's three-stage pipeline. Stage 1 (left) extracts multi-scale features. Stage 2 (center) fuses cross-modal representations via lightweight adaptors. Stage 3 (right) produces the segmentation mask. Dashed arrows denote training-only data flow." |
| "Main results." | "Image classification accuracy (%) on ImageNet-1K and CIFAR-100. We report top-1 and top-5. Best in bold, second best underlined. NAME is our method." |

**The first sentence carries most of the information.** A reader may read only the
first sentence. For a figure it must say what is shown (name, figure type, what the
regions represent). For a table it must say the task, the data, and the metrics.

- Figure first sentence: "[NAME]'s [N]-stage [figure type]. [Component A] (position)
  does X, [component B] (position) does Y."
- Table first sentence: "[Task] results on [dataset]. We report [metric 1] (up or
  down arrow), [metric 2]."

## 3. Figure caption: three sentences

| Sentence | Role | Required | Content |
|---|---|---|---|
| S1 | Subject and viewing instruction | yes | What the figure shows; what each region (left, right, top, bottom, center) stands for |
| S2 | Visual conventions | recommended | Color meaning, line style (solid is inference, dashed is training), arrow direction |
| S3 | Takeaway or caveat | optional | "Note that..." pointing at the key observation, or a caveat such as "X is only active during training" |

## 4. Table caption: three sentences

| Sentence | Role | Required | Content |
|---|---|---|---|
| S1 | Task, metrics, scope | yes | Which task, which dataset, which metrics, metric direction |
| S2 | Format conventions | yes | Meaning of bold, underline, arrows, symbols; which row is the proposed method |
| S3 | Key observation | optional | One line of the main finding, not a repeat of the body analysis |

## 5. Figure against table

| Dimension | Figure caption | Table caption |
|---|---|---|
| Core task | Guide the eye: what is on the left, right, which color means what | Tell the reader what is in the table and how to read the marks |
| Spatial words | Frequent (left, right, top) | Rare |
| Conventions | Colors, line styles, arrows, boxes | Bold, underline, direction arrows, footnote symbols |
| Typical length | 2 to 4 sentences, 40 to 100 words | 2 to 3 sentences, 30 to 75 words |

## 6. Figure caption templates

**Architecture or pipeline figure.**

```
[NAME]'s [N]-stage [architecture type].
[MODULE_A] ([position]) [verb]s [input] to produce [output].
[MODULE_B] ([position]) [verb]s [function].
[MODULE_C] ([position]) generates [final output].
[Conventions: colors, solid or dashed lines, arrows.]
```

Example: "LLM2CLIP's two-stage fine-tuning framework. The embedding module (left)
converts language-model representations into CLIP-compatible embeddings. The
lightweight adaptor (center) couples them to the pretrained vision encoder via
cross-attention. Dashed blocks are frozen; solid blocks are trainable."

**Comparison or result figure.**

```
[What is visualized] on [dataset].
[METHOD] ([color or style]) shows [characteristic] compared with [BASELINE_1] ([style]) and [BASELINE_2] ([style]).
[Key observation: Note that ...]
```

**Concept or teaser figure (Figure 1).**

```
[Problem scenario] versus [our approach].
Left: [what existing methods do], which leads to [failure mode].
Right: [NAME] [key mechanism] to achieve [desired outcome].
[Color or style conventions.]
```

## 7. Table caption templates

**Main results.**

```
[TASK] results on [DATASET(S)].
We report [METRIC_1] (up or down) [, METRIC_2].
Best results in bold, second best underlined.
[NAME] denotes our method.
```

**Ablation.**

```
Ablation study on [DATASET].
Each row removes one component from [FULL_MODEL] (row 1).
We report [METRIC]. The delta column is the absolute degradation from the full model.
```

**Analysis (efficiency, sensitivity).**

```
[Analysis type] of [NAME] under [conditions].
We report [metrics] across [N] [configurations, datasets, settings].
[What is varied, what is fixed.]
```

**Benchmark or resource statistics.**

```
Statistics of [DATASET] compared with existing [resource type].
[NAME] contains [N] samples across [K] [categories], [X] times larger than
[largest existing] in [dimension].
```

Fill every bracket from the paper's own data. Never invent a number to complete a
template.

## 8. Common faults and rewrites

| Fault | Rewrite |
|---|---|
| Label-only caption ("Overview of the framework") | Method name, number of stages, what each region does, where it sits |
| "Experimental results." | Task, dataset, metrics, format conventions |
| Table with no format conventions | State what bold and underline mean, and the metric direction |
| Overlong figure caption (argument that belongs in the text) | Keep what is shown and the one observation; move the analysis to the body |
| No hint where to look | Add "Note that [finding] (highlighted region)." |
| Depends on a term defined only in the body | Define the term briefly in the caption |
| Table caption written as a body sentence | Rewrite as a short standalone description |
| Caption repeats the Method text sentence by sentence | Cut the repeat; keep shown content and conventions |

## 9. Length and what belongs in a caption

| Caption | Sentences | Words | Red flags |
|---|---|---|---|
| Teaser (Figure 1) | 2 to 4 | 40 to 100 | under 25 (not self-contained), over 120 (too long) |
| Architecture or pipeline | 2 to 4 | 40 to 90 | over 100 (probably repeats the Method) |
| Result figure | 1 to 3 | 30 to 70 | over 80 (the body analysis suffices) |
| Main results table | 2 to 3 | 30 to 60 | under 20 (no conventions) |
| Ablation table | 2 to 3 | 25 to 60 | under 20 (delta column unexplained) |
| Benchmark statistics table | 2 to 4 | 35 to 80 | (none) |

Put in a caption: the concrete content shown, the names and functions of the
regions, visual and format conventions, one line guiding the eye, brief
explanation of terms the body has not defined yet, the data source. Keep out:
full performance numbers (the body's job), the method's motivation (the
Introduction's job), long baseline descriptions (Related Work or Setup), and
hyperparameter details (Implementation Details). **[AAAI-derived]** AAAI captions
avoid `\cite`.

## 10. Self-check

- The first sentence says what is shown (figure) or task, dataset, metrics (table).
- Format conventions are stated and match what is actually marked in the table.
- Spatial and visual information is included for figures; a "Note that" hint points
  at the finding.
- A reader who skips the body can roughly understand the figure or table.
- No term appears that only the body defines; no sentence copies the Method.
- **[AAAI-derived]** Figure captions below figures and table captions below tables
  with 10 pt type, per the current author kit; confirm with `venue-compliance`.
