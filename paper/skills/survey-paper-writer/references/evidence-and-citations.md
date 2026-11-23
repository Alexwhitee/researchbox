# Evidence and citations for surveys

## Table of contents

1. Legitimate sources
2. Verification procedure
3. Honest-quote rules
4. When evidence is missing
5. Delegation

This is the survey-specific form of the discipline `paper-writer` applies to
all drafting. It is written for this skill; it is not a copy of that file, so
it will not be kept in byte-sync with it.

## 1. Legitimate sources

A statement in the survey rests on exactly one of:

- the author's own materials (their notes, their definitions, their results);
- a source opened and read in this session, recorded in `notes/literature-notes.md`;
- field common knowledge with no numbers, names or comparisons attached.

Model memory is never a source. A remembered "Smith et al. 2021 showed X" is a
search lead, not a fact, until the source page confirms it.

## 2. Verification procedure

For each candidate reference:

1. Search by exact title, first author and year.
2. Open the source page (venue, DOI, arXiv) and confirm title, authors, year, venue.
3. Open the PDF or full text if a number or a method claim will be made from it.
4. Record the verification state in the note (`verified-full`, `verified-abstract`, `unverified`).
5. Only then add the entry to the `.bib` and cite it.

If the environment cannot retrieve, say so, state which references are therefore
unverified, and write only what the author's materials support. For arXiv
papers, prefer the published venue version when one exists.

## 3. Honest-quote rules

- Paraphrase what the paper reports; do not upgrade "suggests" to "shows".
- A result belongs to its setting: dataset, metric, split, scale.
- Do not merge two papers' numbers into one claim unless the setups match.
- Metadata is not content: citing from an abstract supports only what the abstract states.
- Planned or expected results are never phrased as achieved ones.

## 4. When evidence is missing

Resolve in this order: search again, narrow the claim to what is supported,
ask the author, delete the claim. Do not leave a bracketed tag in delivered text.

## 5. Delegation

Searching broadly and synthesizing evidence: `literature-review-zh` (deep research mode).
Auditing the finished bibliography for existence and metadata: `citation-checker`.
Language-only edits after content is settled: `paper-polish`.
