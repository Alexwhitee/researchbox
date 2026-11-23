# Safe LaTeX editing

## Table of contents

1. Protected items
2. Edit procedure
3. Special characters and macros
4. Source-language edits
5. What verify_edit.py checks and does not check
6. Handling a failed verification

## 1. Protected items

A prose edit may change words and sentence boundaries. It must not change:

- citation commands and their key sets (`\cite`, `\citep`, `\citet`, `\autocite`, `\nocite`);
- `\ref`, `\cref`, `\eqref`, `\label` keys;
- math, inline or display, and math environments;
- the begin/end sequence of environments (figure, table, itemize, theorem, algorithm);
- `\includegraphics`, `\input`, `\include`, `\bibliography` lines;
- numbers in prose (results, counts, percentages, years);
- custom macros that wrap names or terms (`\sys`, `\method`), which keep their macro form;
- `%` comments, unless the user asked to remove them.

Citations stay attached to the claim they supported. Moving a `\cite` across a
clause boundary can change which statement it supports; do it only when the
sentence is rewritten around the same claim, and say so.

## 2. Edit procedure

1. Copy the original passage or file to a scratch name (`before.tex`).
2. Edit one section or one paragraph at a time, not the whole manuscript.
3. Run `python scripts/verify_edit.py before.tex after.tex`.
4. Read the diff itself. The script checks structure, not meaning.
5. If any protected item changed, either revert it or list the change for the user to approve.
6. Rebuild with `compile_paper.py` and confirm no new warnings.

Smallest viable edit wins. A patch that satisfies the request in two sentences
should not touch the surrounding paragraph.

## 3. Special characters and macros

- Escape `%`, `&`, `_`, `#` in text; keep `$...$` intact.
- Non-breaking tilde before a citation: `method~\cite{k}`. Keep it when present and add it when the document's convention uses it.
- Keep `\xspace`-terminated macros as macros. Do not expand `\sys` into the system name.
- Keep the document's quote style, dash style and `e.g.,` / `i.e.,` convention.
- Do not add or remove `\vspace`, `\\`, `\newpage` while editing prose.
- Do not introduce em-dashes; use commas, colons or a new sentence.

## 4. Source-language edits

When the working text mixes languages (a Chinese draft translated into English
LaTeX), the English output must contain no leftover non-English characters
outside intentional `\text{}` content. Back-translations and change logs go in
notes to the author, never into the `.tex` as comments, because comments ship
with arXiv source and journal files.

## 5. What verify_edit.py checks and does not check

Checks: cite, ref and label key multisets, math spans, environment sequence,
include lines, digit sequences in prose, comment lines. It ignores
whitespace-only changes and comment text inside `%` lines when comparing
commands.

Does not check: that a citation still supports its claim, that a rewritten
sentence keeps its meaning, that hedging strength is unchanged, or that a
number kept its unit. Those need a human read, and any change in claim strength
must be flagged to the author, in line with the fidelity rules.

## 6. Handling a failed verification

Report which category changed and show the before and after for it. Common
benign causes: a number moved from digits to words (`3` to `three`), a cite key
reordered inside one command (the script compares key multisets, so order is
fine), a deliberately removed duplicate comment. Benign or not, the user
decides; the edit is not final until they do.
