# Conference rebuttal drafting

## Table of contents

1. Modes and what each needs
2. Response unit anatomy
3. Space budget
4. Safe wording
5. Concern-type patterns
6. One-page PDF format
7. Markdown and OpenReview comments
8. Language

## 1. Modes and what each needs

| Mode | Shape | Watch for |
|---|---|---|
| `per_reviewer` | One reply per reviewer thread | Shared content must not contradict across replies |
| `unified_limited` | One limited text with merged concerns | Keep reviewer IDs so each can find their point |
| `pdf_one_page` | One-page PDF in the venue template | Length, anonymity, no external links, line numbers if required |
| `global_comment` | One platform text box | Character limit; no tables the platform cannot render |
| `hybrid` | Short global summary plus per-reviewer replies | Do not repeat the same paragraph in both |
| `markdown_latex` | Markdown with light math | Plain-text context for every formula; avoid custom macros |

Confirm the mode and the rules (limits, new results, links, supplements,
anonymity) from the venue's current instructions before writing.

## 2. Response unit anatomy

Every paragraph answers one ledger row (or one merged cluster) in four moves:

1. **Name the concern fairly.** One clause, the reviewer's own terms.
2. **State the position.** Agree, clarify, narrow, or disagree with a reason.
3. **Give the evidence.** Existing table or figure, a finished run, or a
   precise derivation. Cite the location.
4. **State the change.** What the revised manuscript will say and where.
   Skip this move if the change is `none`.

Lead with the answer, not with thanks. A short opening thanks plus the two or
three strongest verified shared strengths is enough.

## 3. Space budget

1. Count the limit in the venue's unit (words, characters, one page).
2. Reserve space for P0 rows first, about two thirds of the total.
3. P1 rows get a few sentences each. Merge duplicates across reviewers.
4. P2 rows go into one compact line or list ("Typos and notation in R3.M1 to
   R3.M4 will be fixed").
5. A table is worth its space only if it replaces several sentences of numbers.

Questions (as opposed to weaknesses) usually need two or three sentences and a
pointer; long proofs in reply to a question read as defensive.

## 4. Safe wording

Prefer:

- "We apologize for the lack of clarity; Sec. 3.2 states that ..."
- "To address this, we will add the following clarification in Sec. 3.2: ..."
- "This is a valid limitation; we will narrow the claim to ..."
- "Within the rebuttal window we can report X; a full extension needs Y."

Avoid:

- "The reviewer is wrong", "you misunderstood", "obviously", "clearly" used to
  correct someone.
- "significantly", "robust", "state of the art" without the supporting number.
- "we have shown" for anything not in the paper or in a finished run.
- Promises of experiments or results that do not exist.
- Over-apologizing, which weakens the argument.
- Flattery aimed at reviewers or the AC.

If a reviewer misread the paper, treat it as a writing failure to fix: explain
the intended meaning, point to the text, and say what will be reworded.

## 5. Concern-type patterns

- **Misunderstanding**: restate their reading neutrally, give the passage, add
  one concrete fact, say what is reworded.
- **Evidence gap**: give the finished result with setting and metric, or the
  existing table. If not run, say what is planned only where allowed, and
  narrow what the paper claims meanwhile.
- **Novelty**: name the closest prior work they cite, state the technical
  difference, concede real overlap where it exists.
- **Baseline fairness**: state the protocol, report the comparison under the
  matching protocol, or explain why it cannot be matched.
- **Scope or overclaim**: concede the scope, restate what remains supported,
  give the edit.
- **Theory**: point to the assumption or derivation, or acknowledge the gap and
  state the corrected claim.
- **Efficiency**: give measured numbers with hardware and setting, or the
  analytic complexity.

## 6. One-page PDF format

`assets/one-page-rebuttal-template/` holds a two-column one-page template in
the CVPR/ECCV author-kit style (class files, bibliography style, abbreviation
package). Use it only when the user confirms it matches the target venue and
year; otherwise use the venue's official kit. Before use:

- Set paper ID, venue name, and year; remove the template's instruction text.
- Keep the title off if the venue says it is not required.
- Keep line numbers if the venue requires them.
- Do not alter margins or fonts; over-length responses may be rejected unread.
- Do not reuse figure, table, or reference numbers from the main paper without
  disambiguating them.
- Compile locally if a TeX toolchain exists, then check the page count. If none
  exists, use Overleaf or tell the user the page count is unchecked.

## 7. Markdown and OpenReview comments

- One heading per concern ID; keep the reviewer's ID visible.
- Tables only if the platform renders them; otherwise lists.
- Put formulas in plain text as well, in case rendering fails.
- Preview the paste if the platform's behavior is uncertain.
- No external links unless the rules say links are allowed.

## 8. Language

Discuss choices with the user in their language. Submission-facing text is in
the venue's language, English by default. Keep exact metric, method, dataset,
and reviewer wording; translate only the explanatory prose. Turn Chinese
strategy notes into professional English, not a literal rendering.
