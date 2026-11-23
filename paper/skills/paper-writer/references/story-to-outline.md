# Story to outline: from scattered notes to one paper story

## Table of contents

1. When to use this procedure
2. What you produce
3. The steps
4. Failure modes
5. Calibration spec

## 1. When to use this procedure

Use it when the ideas for a paper already exist, scattered across meeting
notes, drafts, code, chat threads, earlier reviews, and reading lists, and the
author needs one coherent story and a section-level outline for a target venue.
Its first rule is to invent nothing. If the record is only a notebook and a short
reading list, interview the author with pointed questions first and skip the
questions the notebook already answers.

## 2. What you produce

Keep these as plain files next to the paper:

1. **Digest**: what each source says, with dates, and where sources disagree.
2. **Outline**: the problem, why it is hard, why existing work falls short, the
   key idea, one core contribution with supporting contributions, the evaluation
   questions with what would refute each claim, and a skeleton of every section
   with a page budget.
3. **Calibration spec** (one page): the framing, facts to state carefully ("say
   X, never Y"), the evaluation questions, and the terms. Every later document is
   checked against it.

## 3. The steps

**1. Read the whole record before writing anything.** List every source with its
date. Mark what is a decision, what is a proposal, and what is a guess. A later
statement by whoever decides the framing outranks an earlier one and outranks
any reviewer's suggestion; dropping an agreed element needs their words.

**2. Connect the dots; invent nothing.** Join facts across sources. Label every
proposal that is not in the record as "mine, pending". Never merge two projects.
Done when each proposal is labeled and each agreed element has a stated fate.

**3. Place the idea in its intellectual history.** For each era of approaches:
the constraint that held it in place, and what it could not see. Say what change
makes the idea possible now (often a change in cost, scale, or data), and where
that change does not hold. Check every "no earlier approach did X" against the
papers themselves; narrow any claim a single counterexample breaks.

**4. Read the closest work in depth, with one shared set of dimensions.** Fix
the dimensions (goal, what it builds, how it is built, behavior at run time,
handling of variation, validation, evaluation, stated limits). For each close
paper, fill every cell from the paper or code with a cited location. Then write
three sentences per work: the overlap to concede, the difference to claim, and
the objection a reviewer would raise. Do not judge from abstracts or READMEs, and
do not inflate or shrink the overlap.

**5. Decide what is new: one core contribution.** For every novelty claim, state
the strongest case that prior work already does it, then the defense. Prior work
covers a claim if someone could use it as it stands, with little effort, to do
what you do (a default suited to systems venues; for ML venues, conceptual
overlap also counts against novelty, so name close conceptual work). Keep work
that inspired you separate from baselines you must beat. Result: one core
contribution, supporting contributions beneath it, and for every other claim a
verdict (survives, becomes a measurement, becomes a design choice, narrowed, or
dropped). Positioning rests on two or three differences in mechanism, not on a
feature checklist table. Answer: could a simpler method produce the same result?
If yes, say why it does not suffice.

**6. Choose one framing.** A draft that tries to be several papers fails. Table
the candidate framings with columns: the claim in one plain sentence, what the
paper must show, what it can drop. Recommend one and say why not the others. Ask
the author to choose. Done when a fresh reader restates the paper in one sentence
and gets it right.

**7. Draft the skeleton.** Outline the Introduction (see `paper-writer`), the
motivation around one simple real example, and every other section with a page
budget. Include: a running example detailed enough to exercise every mechanism; a
table mapping each supporting contribution to the step of the running example
that exercises it; a one-sentence sketch of Figure 1; a claims-by-evidence grid
(one row per claim, one column per kind of evidence, with measured cells kept
apart from cells still to run); and a page map.

**8. Tie every claim to an evaluation question that could refute it.** List the
questions a skeptical reviewer would ask, in the order they would ask them. For
each: the contribution it tests, the metric, the success criterion set in
advance, the result that would refute the claim, and the baselines (the existing
approach, ablations of your design, the strongest alternative given the same
budget). Add a takeaway sentence per question. Also list every requirement
between the goal and the output, the property each forces, and whether a known
technique already meets it; confirm the contribution covers what is fundamental
and the rest is engineering. Moving an aim the advisor stated into "not claimed"
needs the advisor's agreement.

**9. Converge.** Run review rounds: a fresh reader checks that each fix holds
everywhere the point appears, and finds contradictions, terms used before they
are defined, and success criteria that cannot decide their question. Repeat
until a round finds nothing critical or major. For a planning document cap this
at three rounds and count only findings that change a claim. Then write the
calibration spec and check every document against it. After each meeting or new
result, recalibrate the outline against the notes.

**10. Hand off.** Fill the contributions with their evidence status (missing
until results exist), the section architecture from the page map, and the locked
terms from the spec. Drafting then goes to `paper-writer` section by section,
starting from the Introduction draft.

## 4. Failure modes

| Symptom | How to catch it | What to say |
|---|---|---|
| A story nobody can follow | Working files pasted together, internal labels in prose | Rebuild it in paper order with plain words and a figure for each main point |
| A problem statement nobody can check | No unit, ground truth, or blind spots | Fill in unit, input, output, ground truth, how records are generated, each record's blind spot |
| An evaluation plan that only lists metrics | No setup, nothing on data still to gather | Add the inventory of what exists and an available-versus-needed table |
| Story built from one source | The digest cites one document | Read the repository, earlier notes, and code; what contradicts this? |
| Claims taken from abstracts | Ask where each claim came from | Show the quote or the code line |
| Over-reaction to a loose resemblance | "Already done" with no defense written | Argue it both ways: could they use it as it stands? |
| Novelty as a checklist table | Rows of checkmarks | Give two or three differences in mechanism |
| Several papers in one | You cannot state the paper in a sentence | Table of framings; pick one; cut the rest |

## 5. Calibration spec

One page. Contents: the core contribution and its supports; "say X, never Y"
facts; the evaluation questions; the terms, one name per concept. A planning
document is checked with a lighter profile than prose: coin about ten new terms
at most and define each where it first appears; keep citations out of running
text; no process asides to the reader; the Introduction draft may restate later
sections.
