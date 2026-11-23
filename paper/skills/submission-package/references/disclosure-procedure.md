# Disclosure procedure

## Table of contents

1. What this procedure produces
2. Step 1: the use ledger
3. Step 2: classify what the tool actually did
4. Step 3: decide whether the venue requires a statement
5. Step 4: draft the statement
6. Step 5: placement
7. Halting rules
8. What to keep out of the statement

## 1. What this procedure produces

One or more disclosure blocks, one per placement channel the venue names (for
example an Acknowledgements paragraph, a Methods paragraph, a cover-letter
sentence), plus a short audit list of open items. Every fact in a block comes from
the author's confirmed ledger. The model never reconstructs from memory what tools
the author used.

## 2. Step 1: the use ledger

Ask the author for, or read from the workspace, one record per distinct
tool-and-task pair. Do not merge two tools or two tasks into one generic line.

| Field | Meaning |
|---|---|
| tool | product name as the author would cite it |
| provider | developer or manufacturer |
| version | model or tool version, if the author knows it |
| dates | when it was used, if the venue asks |
| purpose | what the author wanted from it |
| category | one row of the category table below |
| operation | what the tool actually did, from the operation list below |
| targets | which parts of the paper or artifacts it touched |
| context | manuscript preparation, or part of the research itself |
| oversight | what the author did with the output (reviewed, edited, verified against data) |
| status | USED, NOT USED, or UNCERTAIN |

Every record is USED, NOT USED, or UNCERTAIN. UNCERTAIN blocks drafting until the
author confirms. A use that fits no category is kept in the author's own words and
stops the process until the author maps it; it is never dropped and never relabelled.

Categories: research assistance (search, annotated bibliography); citation checking;
drafting assistance (section drafting, paraphrase, outline); revision assistance
(including drafting reviewer responses); editing assistance (grammar, style,
formatting); analysis assistance (the tool ran computations that produce reported
results); visual or media assistance (figures, graphical abstracts, images); code
assistance; simulated peer review of the draft.

`assets/use-ledger.csv` is the intake template.

## 3. Step 2: classify what the tool actually did

Classify by the operation, not by the category label.

| Operation | Rule |
|---|---|
| GENERATED | the tool produced new content |
| SUBSTANTIVELY_DRAFTED | the tool created, replaced, or restructured substantive text, claims, reasoning, interpretation, or conclusions |
| EDITED | non-substantive surface correction only |
| ANALYSED | the tool ran computations behind reported results |
| SEARCHED | literature or data search |
| CHECKED_CITATIONS | verified references or claim-to-source links |
| FORMATTED_CITATIONS | converted citation formats |

A rewrite that replaces substantive content is SUBSTANTIVELY_DRAFTED even if the
author calls it "revision". If the boundary between EDITED and SUBSTANTIVELY_DRAFTED
is unclear, do not choose the lighter label: ask the author, and keep it unresolved
until answered. Many venues exempt pure language editing and require disclosure of
anything beyond it, so this one distinction decides whether a statement is needed.

Targets: whole paper, title, abstract, introduction, methods, results, discussion,
conclusion, interpretation of results, core argument, novelty claim, a figure or
media item, original research data, the research process, a supporting data file,
a reference, code, peer-review material, other (author's words).

## 4. Step 3: decide whether the venue requires a statement

1. Look the venue up in `references/venue-policy-anchors.md`. If it is absent, stop
   and ask the author for the official policy page or its text. Pasted policy text
   is evidence the author supplies for this one run; it is quoted with its source
   and date, never generalised.
2. Compare the ledger with the policy's trigger. Three outcomes:
   - REQUIRED: at least one USED operation falls inside what the policy asks to be
     disclosed.
   - NOT REQUIRED: every USED operation falls inside an exemption the policy states
     (for example language-only editing where the policy says so), or nothing was used.
     Report the decision and the policy line it rests on; write no statement.
   - UNKNOWN: the policy text does not settle it. Say so and ask the author to check
     with the venue; do not guess toward the lighter outcome.
3. Check prohibited uses against the ledger before writing anything. If a ledger
   entry falls in a use the venue prohibits, report that to the author instead of
   drafting a statement that conceals it.

## 5. Step 4: draft the statement

- Use only confirmed ledger values. Name each tool exactly once per identity, with
  provider and version when the policy asks for them and the author has supplied them.
- If a value the policy requires is unknown, halt and ask. If the policy does not
  require it, leave it out rather than inventing it.
- Include the policy's required elements: typically tool name, what it was used for,
  which parts of the work, and that the authors reviewed the output and take
  responsibility. Include the responsibility sentence only because the author
  confirmed it is true.
- Do not hard-code a product name as the tool. Do not emit bracket placeholders in
  delivered text.
- Match the venue's voice and location. One block per channel; do not paste the same
  paragraph in two places unless the venue asks for identical text.
- Use `assets/disclosure-statement.md` as the skeleton.

## 6. Step 5: placement

Give the author, per block: the section or form field, the policy line that sets
the location, and the date of the policy snapshot used. If the venue asks for the
statement in the cover letter as well (several do), add one sentence to the cover
letter, drafted from the same ledger.

Where a policy conditions disclosure on extra facts, ask for them: permission or
licence for protected material fed to a model, rights for AI-generated images,
prompts and outputs offered as supplementary files, extent of human oversight.

## 7. Halting rules

Stop and ask instead of drafting when:

- a use is UNCERTAIN or fits no category;
- the venue is not in the anchors file and no official text was supplied;
- a policy-required field (for example a tool version or date of use) is unknown;
- EDITED versus SUBSTANTIVELY_DRAFTED is unresolved;
- the ledger shows an AI tool proposed as an author. All venues in the anchors file
  state that AI tools cannot be authors; remove it from the author list.

## 8. What to keep out of the statement

- Claims about verification the author did not do.
- A use the author did not report, or a softened description of one they did.
- Tool capabilities, marketing language, or speculation about how the tool works.
- Anything about peer review the venue forbids (for example putting an unpublished
  manuscript into a public tool); flag it to the author instead.
