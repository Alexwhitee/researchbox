# Content lock: what it checks and how to read it

## Table of contents

1. What the script compares
2. Reading each category
3. Blind spots
4. Semantic review after the script
5. Options and exit codes

## 1. What the script compares

`scripts/content_lock.py ORIGINAL REVISED` builds a snapshot of each version
and reports, per category, what was removed and what was added. Counts are
multisets, so a number that appears twice and is now written once shows up as
removed. Order is ignored.

| Category | Kind | What is counted |
|---|---|---|
| Numbers | hard | numbers with their sign, decimals, thousands separators, `%`, common units, multipliers, and p-values such as `p = 0.03` |
| Citations | hard | author-year (`Smith et al. (2020)`, `(Lee, 2021; Kim 2019)`), numeric (`[3, 4]`, whitespace ignored), and each key inside LaTeX `\cite`-family commands |
| References | hard | LaTeX `\ref`, `\eqref`, `\cref`, `\label` keys, and plain mentions such as `Figure 3`, `Table 2`, `Sec. 4`, `Eq. (2)`, `Theorem 1` (normalized, so `Fig. 3` equals `Figure 3`) |
| Identifiers | hard | DOIs and URLs, trailing punctuation removed |
| Code and math | hard | fenced and inline code, `$...$`, `\[...\]`, and LaTeX math environments, compared as whole spans |
| Terms | hard | exact strings listed one per line in `--terms-file` (method names, dataset names, defined terms) |
| Entities | soft | acronyms, CamelCase and hyphen-number names (`BERT`, `ResNet-50`, `GPT-4`) and capitalized words inside a sentence |
| Hedges | soft | may, might, could, suggests, appears, likely, approximately, consistent with, and similar |
| Boosters | soft | prove, demonstrate, establish, confirm, show, clearly, always, must, best, unprecedented, and similar |
| Negation | soft | not, no, never, without, nor, cannot, and `n't` forms |
| Causal | soft | leads to, results in, causes, because, due to, therefore, thus, and similar |
| Quantifiers | soft | all, every, most, some, only, always, never, nearly, and number words (one to billion, half, twice) |

Before counting, the script masks citations, references, identifiers, code and
math, and LaTeX layout arguments (`\includegraphics[width=...]`, `\vspace`,
`\setlength`), and drops LaTeX comments, so layout numbers and cite keys do not
pollute the prose categories.

## 2. Reading each category

- **Numbers differ.** Either the author's data changed (confirm with them) or
  the edit altered a figure, a unit, a rounding, or a p-value sign. Treat every
  one as an error until shown otherwise. A change from `23.4%` to `23.4
  percent` is a unit change the script cannot tell from a different number.
- **Citations differ.** Check three things: was a citation lost, was one added
  that the author never supplied, and did one move away from the claim it
  supports (the key is still present but now attached to a different clause).
  The script sees the first two; the third needs reading.
- **References differ.** A moved figure or table call-out may be intended, but a
  changed number usually means the sentence now points at the wrong item.
- **Code and math differ.** Equations and code are not language; the language
  pass should not touch them.
- **Hedges and boosters.** Look for a weaker word replaced by a stronger one
  (suggests to shows), or a hedge lost in a sentence split. Match verbs to
  evidence strength: strong verbs only on solid evidence, medium for
  reasonable-but-open findings, weak for speculation. A change of inflection
  alone (suggests / suggest) is noise.
- **Negation.** A lost negation can flip the claim. A negation removed from a
  rhetorical contrast ("not only X but also Y") is usually fine; a negation
  removed from a limitation, a non-significant result, or a gap in the
  literature is not.
- **Causal.** Association turned into causation is the most common silent
  upgrade (`was associated with` to `led to`). The reverse also matters.
- **Quantifiers.** `some` to `most`, `often` to `always`, `two` to `both`.
  Number words are counted here, not under numbers, so `three` versus `3` shows
  up as a soft difference.
- **Entities.** A removed name may mean a pronoun replaced it, which can leave
  the sentence without a clear referent. A new name is a new claim.

## 3. Blind spots

The script cannot see:

- subject and object swaps (`A reduced B` and `B reduced A` have the same
  words);
- moved conditions and scope (`on this dataset` dropped or attached elsewhere);
- changed pronoun targets, tense, and temporal order;
- a quantity restated in a different form (`half` and `50%`, `two-fold` and
  `2x`);
- numbers inside figures, tables, and images;
- text that is the same word-for-word but now sits under a different heading.

DOCX input is read as body paragraphs only; tracked changes, comments,
footnotes, and text boxes are not read. PDF is not accepted: export an editable
source.

## 4. Semantic review after the script

After the status is clear, put the two versions side by side and answer for
every changed sentence:

1. Is any fact, source, or number present that the original did not have?
2. Was a correlation turned into causation, a "may" into a certainty, or the
   scope widened?
3. Did a citation, a negation, a condition, a comparative, or an exception get
   lost when a sentence was split or merged?
4. Does each citation still sit next to the claim it supports?
5. Was anything made "more natural" in a way that introduced an odd variation,
   an error, or an irrelevant detail?
6. Does the change matter for the argument, or only for the wording?
7. Are the terms the author defined still used with one name and one meaning?

Every "not sure" is a place to flag for the author, not to decide alone.

## 5. Options and exit codes

```bash
python scripts/content_lock.py before.md after.md                 # markdown report
python scripts/content_lock.py before.md after.md --format json   # machine-readable
python scripts/content_lock.py before.md after.md --terms-file terms.txt --strict
```

- `--terms-file`: UTF-8, one exact string per line; each is counted by plain
  substring.
- `--strict`: exit 1 when the status is FAIL. Without it the exit code is 0
  even for a FAIL, so read the status line.
- Exit 2 means an input problem (missing file, unreadable DOCX, PDF given).
- Use `-` for one input to read it from standard input.
