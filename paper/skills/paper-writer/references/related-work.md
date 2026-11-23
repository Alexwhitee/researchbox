# Related Work: position, do not survey

## Table of contents

1. Job of the section
2. Where to put it
3. The three moves
4. Organization strategies
5. Bridge, cut, leave: phrasing without making enemies
6. Handoffs to the Introduction and Method
7. Anti-patterns
8. Questions the section must answer
9. Self-check

## 1. Job of the section

Related Work is a positioning tool, not a literature survey. Every cited work is
there to place this paper's contribution. A reader should finish it knowing
exactly where the paper sits in the literature and what separates it from the
closest work. A full survey belongs in `survey-paper-writer` or `literature-review-zh` (deep research mode).

## 2. Where to put it

Choose by whether the paper must defend or establish its positioning.

- **After the evaluation** (common in systems papers): a confidence signal. The
  reader understands why existing work is insufficient after seeing the results.
  Use when novelty is mainly empirical.
- **Early, or woven into background** (common in ML papers): the landscape has to
  be established before the contribution makes sense.

Follow the target venue's convention; if unsure, read two or three recent
accepted papers from the venue.

## 3. The three moves

**Move 1, category clustering.** Group prior work into 2 to 4 categories named by
approach type (for example rule-based, learned, hybrid), never by individual
paper. More than four categories usually means the right abstraction has not been
found. Test: can a reader hold the whole taxonomy in working memory?

**Move 2, per-category limitation.** After each category, state its limitation.
The limitation must be structural (an inherent property of the approach), not
quantitative ("did not do enough"). Structural limitations motivate new
approaches; quantitative gaps motivate more experiments. Test: does the
limitation connect to a feature of this paper's method that addresses it?

**Move 3, positioning sentence.** One sentence placing the paper relative to the
whole landscape: "Unlike X, our approach provides Y while maintaining Z." or "This
paper does not compete in category X; it opens category Y." Test: does it name the
paper's key abstraction, and is it honest about what the paper does not do?

## 4. Organization strategies

- **By technical line** (usually best): one subsection per line of work, 3 to 5
  representative works each, each ending with how this paper differs. Fits papers
  with several technical contributions, each matching a method subsection.
- **By task or domain**: one subsection per task, plus one for cross-cutting
  techniques. Fits papers spanning several tasks or benchmarks.
- **Single run of text**: one or two natural paragraphs, each on one theme, with
  no subheadings. Fits a paper with a single main line of related work; it is the
  most compact.

Pick subsections when there are three or more directions and plain paragraphs when
there are two or fewer. Avoid the middle.

## 5. Bridge, cut, leave: phrasing without making enemies

Template for each group:

1. Credit: "X has been widely adopted for...", "Recent work [cite] made progress in..."
2. Limit: "However, these methods typically rely on..., which..." with a concrete
   technical reason.
3. Contrast, then leave: "In contrast, our approach...", "Unlike methods that...,
   we..." Do not keep comparing after the contrast.

Also available: integrate rather than cut ("Building on [cite], we...", "We adopt
the [component] from [cite] and extend it to...").

Avoid: "X failed to..." (use "X focused on a different setting"); "X is limited"
with no technical reason; a pile of citations followed by "none of them does what
we do" (it dismisses a field; group them and close each group with the difference
from that group); omitting obvious related work (add it, or say in one sentence why
it is not relevant).

## 6. Handoffs to the Introduction and Method

- The last sentence of Related Work should lead into the Method: "In summary,
  existing methods [gap]. Our method addresses this by [one-sentence preview]."
- The Introduction's limitation paragraph is macro (two or three mainstream
  directions, low citation density, aimed at the one pain point); Related Work is
  micro (each direction in detail, higher citation density, a map of the field).
  They must not repeat each other.

## 7. Anti-patterns

1. Exhaustive survey: if it runs far beyond the venue's usual length it is a
   survey. Cut to representative examples per category. A common budget is about
   one page for a conference paper **[AAAI-derived]**.
2. Symmetric treatment: do not give every category equal space; weight toward
   what matters for positioning.
3. Missing positioning sentence: reviewers will ask how this differs from X.
4. Tutorial paragraphs explaining concepts the venue audience already knows.
5. A citation list with no argument.
6. Introducing a work in more than about two sentences when it is not the closest
   competitor.

## 8. Questions the section must answer

1. What are the 2 to 4 approach families, and what is each one's structural
   limitation?
2. Which single work is closest, and how exactly does this paper differ?
3. What does this paper deliberately not do?
4. Does the positioning sentence name the key abstraction from the Introduction?
5. If a reviewer asks "how is this different from [closest work]?", is the answer
   already on the page?

## 9. Self-check

- Placement is deliberate and fits the venue.
- 2 to 4 categories, named by approach, each with representative examples only.
- Every category has a structural limitation tied to a feature of this paper.
- There is a positioning sentence, and it is honest.
- No tutorial paragraphs; no bibliography padding; no vague criticism.
- The baselines named here are the baselines used in the evaluation.
- The positioning sentence agrees with the key abstraction in the Introduction.
- **[AAAI-derived]** Within the page budget; citation style follows the author
  kit (author-year, natbib); for anonymous review, self-citations are written in
  the third person with full references, and wording that identifies the authors
  is removed.
