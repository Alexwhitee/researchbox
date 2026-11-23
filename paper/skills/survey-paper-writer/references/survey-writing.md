# Writing a survey

## Table of contents

1. Section roles
2. Weaving versus listing
3. Citation density and attachment
4. Tone and calibration
5. Paragraph moves
6. What to avoid

## 1. Section roles

| Section | Job | Common failure |
|---|---|---|
| Abstract | Scope, organizing idea, main findings, open directions | Reads like a topic announcement |
| Introduction | Why the field needs organizing now, the contribution claim, scope rules, reading map | Overpromises coverage |
| Background | Definitions and notation the taxonomy needs; the minimum a newcomer requires | Becomes a textbook chapter |
| Taxonomy overview | The axes, the tree, a table mapping papers to cells | A list of paper names |
| Category sections | Each category: shared idea, representative works, how members differ, limits | One paper per paragraph |
| Comparison and analysis | Cross-category comparison on shared criteria; trends the notes support | Opinion unmoored from the tables |
| Open problems | Specific, evidence-linked gaps and what would close them | Generic "future work" |
| Conclusion | What the reader can now do; no new claims | Introduces new citations |

For the Introduction itself, write the sequence directly: the motivating need,
the gap in existing surveys, the contribution, the map. `paper-writer` is built
for Technique and New Problem/Setting papers and has no survey type, so reuse
only its citation and evidence discipline, not its six-paragraph flowchart.

## 2. Weaving versus listing

Listing: "Smith et al. proposed A. Jones et al. proposed B. Lee et al. proposed C."
Weaving: group by the idea they share, then state how they differ on a shared
criterion, in one sentence where possible: "A and B both learn the mapping
end to end, but A needs paired data while B does not; C relaxes the pairing
further at the cost of a stronger prior."

Each category section follows the same arc: the shared principle, the main
variants and what separates them, the evidence on where each works, the known
limits. Parallel structure across categories lets the reader compare.

## 3. Citation density and attachment

- Cite every non-trivial claim, comparison or quantity; avoid three consecutive sentences with no citation outside the abstract and definitions.
- A citation goes next to the claim it supports, not at the end of a paragraph that mixes claims.
- Cite the original source for a method; cite a survey for an overview statement, and say so.
- Cite figure or table content from other papers in the caption.
- Track the share of recent work and the spread of authors; one group should not carry a category by default.

## 4. Tone and calibration

- State what a paper reports, not what it "proves", unless it proves it.
- Separate reported results from your interpretation; mark interpretation as yours.
- Use comparison words (outperforms, faster, more robust) only where the survey shows a comparison under comparable conditions; otherwise say the papers use different setups.
- Name limits of the survey itself: search record, language, venue coverage.

## 5. Paragraph moves

- Open with the claim the paragraph earns, then support it.
- Vary paragraph length; one idea each.
- Define a term once, where the reader first needs it, and keep it fixed.
- Use short forward and backward pointers sparingly ("Section 5 compares these").

## 6. What to avoid

- Chronological storytelling as the main structure.
- Importance words without evidence ("seminal", "groundbreaking").
- Copying another survey's sentences or structure; cite and extend.
- Padding sections to equalize length; report imbalance instead and explain it.
- Placeholder tags in delivered text.
