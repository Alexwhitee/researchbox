# Comparison tables and figures

## Table of contents

1. When a visual is warranted
2. Visual types for surveys
3. Comparison table rules
4. Figure rules
5. Sourcing and permission
6. Hand-offs

## 1. When a visual is warranted

Plan visuals from the approved outline, one purpose each. Do not invent a
section to host a diagram. A survey usually benefits from at least a taxonomy
tree, a paper-by-category table, and one comparison on shared criteria.

## 2. Visual types for surveys

| Content | Visual |
|---|---|
| Three or more related concepts | Concept map |
| Taxonomy and categories | Classification tree |
| Process or pipeline common to a family | Flowchart |
| System or reference architecture | Architecture diagram |
| Historical development | Timeline (supporting, not the main axis) |
| Methods compared on criteria | Comparison table, optionally a plot |
| Decision guidance for practitioners | Decision tree |
| Paper counts by year or category | Bar or stacked chart, labelled with the search window |

## 3. Comparison table rules

- Rows are methods or papers, columns are criteria chosen in the plan; define each criterion in a sentence before the table.
- Every cell comes from a note; a missing value is `n/r` (not reported), never a guess.
- Numbers from different papers are comparable only under the same dataset, split and metric; if they are not, say so in the caption and do not rank.
- Order rows by taxonomy cell, not by score, unless the table's point is ranking.
- Use compact symbols only if a legend sits in the caption.
- Prefer `booktabs`; set column widths with `p{...}` before shrinking fonts. For layout problems see `latex-toolkit`.

## 4. Figure rules

- Taxonomy tree: leaves are categories with a representative citation or count, not every paper.
- Labels use the same category names as the text and tables.
- Readable at print size and in grayscale; vector output where possible.
- Plots: axes labelled with units, the data source and window in the caption.
- For design advice on figure type and layout, use `presentation-pipeline` (figure design mode); to rebuild a reference figure as editable source, use `drawio-figures`.

## 5. Sourcing and permission

- A figure or table adapted from a paper cites it in the caption.
- Reusing a figure verbatim needs the publisher's permission or an open license; redraw from the idea when unsure, and cite.
- Numbers in a figure trace to notes; keep the data file beside the figure source.

## 6. Hand-offs

Table or figure source in LaTeX that will not build: `latex-toolkit`.
Language in captions and prose: `paper-polish`.
