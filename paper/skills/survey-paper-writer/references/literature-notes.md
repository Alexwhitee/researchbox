# Literature notes and screening

## Table of contents

1. Why notes exist
2. Screening log
3. Note format
4. Verification states
5. Keeping notes honest
6. Bibliography entries

## 1. Why notes exist

Citation-only writing drifts: a sentence cites a paper for something the paper
does not say. Notes keep the claim and its source adjacent. The entry template
is in the project folder at `notes/literature-notes.md`, created by
`survey_scaffold.py init`.

## 2. Screening log

`notes/screening-log.csv` has the columns `key,title,year,source,decision,reason,category`.

- One row per screened paper, kept or dropped, in the order screened.
- `decision` is `include`, `exclude`, or `unsure`; `unsure` is resolved before drafting.
- `reason` quotes the inclusion or exclusion rule that applied. An exclusion with no rule behind it means the rule is incomplete: fix the rule.
- The counts (identified, screened, included) go into the survey's method paragraph.

## 3. Note format

Keep each entry to three to six bullets:

- Source URL or DOI, and the date the page was opened.
- One-sentence contribution, in your words.
- Taxonomy cell.
- Why it is cited: the section and the specific claim.
- Evidence: dataset, metric, number, setting, exactly as reported.
- Limitations the authors state.

If a key number matters, record where it appears (table, section). Do not
average, round or convert units inside the note; do that in the survey's own
table with the arithmetic shown.

## 4. Verification states

| State | Meaning | May support |
|---|---|---|
| verified-full | Full text opened and read for the claim | Strong claims, numbers |
| verified-abstract | Title, authors, year, venue and abstract confirmed; body not read | Existence, scope, headline contribution as the abstract states it |
| unverified | Could not open source or metadata mismatch | Nothing; do not cite |

Comparison tables take numbers only from `verified-full` entries. A
"grey zone" paper (found but metadata disagrees across sources) is unused
until resolved.

## 5. Keeping notes honest

- Write notes as you read; reconstructing them later reintroduces memory as a source.
- Quote sparingly and mark quotes; paraphrase otherwise.
- Record disagreements between papers instead of smoothing them over.
- Note when a paper's claim is about its own setting and does not generalize.

## 6. Bibliography entries

Add an entry only after the source page confirms title, authors, year and
venue. One key scheme throughout, for example `firstauthorYEARfirstword`.
Protect capitalization in titles with braces, escape special characters, put no
`%` inside entries, and prefer the published version over the preprint when
both exist. Hand the final file to `citation-checker`.
