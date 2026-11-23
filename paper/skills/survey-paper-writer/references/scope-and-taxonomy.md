# Scope and taxonomy

## Table of contents

1. Contribution claim
2. Scope rules
3. What makes a taxonomy work
4. Common taxonomy axes
5. Testing and freezing
6. Failure patterns

## 1. Contribution claim

Before searching widely, find the surveys already published on the topic and
write one sentence on what yours adds. Acceptable additions: a newer window, a
different organizing axis, a cross-field bridge, a deeper treatment of an
under-covered branch, a quantitative comparison, a unified formalization. "More
recent papers" alone is weak unless the field moved. If no addition can be
stated, tell the author before any writing starts.

## 2. Scope rules

Write scope so a stranger can apply it:

- Inclusion rule, one sentence: for example, "peer-reviewed or archived preprints
  from 2018 onward that propose a method for task T and report results on at
  least one public benchmark".
- Exclusion rule, one sentence, with the main near-miss named.
- Time window with an as-of date written in the plan.
- Named adjacent topics left out, each with a reason (covered elsewhere, different community, immature).

The Introduction repeats these rules in prose; the Background section justifies them.

## 3. What makes a taxonomy work

- **Mutually exclusive placement**: each paper has one primary cell; cross-listing is explicit and rare.
- **Collectively exhaustive for the scope**: an "Other" cell above ten percent of papers means the axes are wrong.
- **Same grain**: sibling categories cover comparable amounts of work and comparable levels of abstraction.
- **Reader's question**: each axis answers something a practitioner chooses between (data assumption, supervision, architecture family, objective, deployment constraint).
- **Stable names**: category labels are noun phrases used the same way everywhere, including tables and figures.

## 4. Common taxonomy axes

Pick two or three, not eight.

| Axis type | Examples |
|---|---|
| Problem setting | supervised, semi-supervised, few-shot; static, streaming |
| Method family | by core mechanism, not by paper name |
| Input or modality | text, image, graph, multimodal |
| Objective or principle | what is optimized, what is assumed |
| Evaluation target | accuracy, robustness, efficiency, fairness |
| Application domain | when domain drives method choice |
| Chronology | only as a supporting timeline, never as the main axis |

## 5. Testing and freezing

1. Place five papers the author knows well. Do any fit two cells, or none?
2. Draw the classification tree. Is any branch a single paper?
3. Write one sentence per category stating what its members share. If you cannot, merge or split.
4. Ask the author to approve the axes and labels. After approval, changes need a note in `plan.md`.

## 6. Failure patterns

- Taxonomy is the table of contents of the three papers the author read first.
- Categories mix axes (one by mechanism, another by application) without saying so.
- A branch exists because many papers share a venue, not a idea.
- The taxonomy is never used again after the section that introduces it; good taxonomies reappear in tables, comparisons and open problems.
