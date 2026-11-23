# Quality gate

## Table of contents

1. How to run it
2. Gate list
3. Reading survey_check.py output
4. Issue ledger conventions
5. Delivery checks

## 1. How to run it

1. Run `python scripts/survey_check.py --project-dir <dir> --bib <file>`.
2. Walk each gate below against the manuscript. Each gate is `clear`, `open`, or `not run`.
3. Fix open gates, rerun, and report the final state. Do not report a gate as clear without evidence.

## 2. Gate list

| Gate | Question | Severity |
|---|---|---|
| Contribution | Does the paper state what it adds to existing surveys, and does the body deliver it? | CRITICAL |
| Scope | Are inclusion and exclusion rules stated, applied, and consistent with the search record? | CRITICAL |
| Citation | Is every reference verified, and does each claim match its note? | CRITICAL |
| Taxonomy | MECE enough, same grain, reused in tables and analysis? | MAJOR |
| Coverage | Are key works of each category present, including foundational and recent ones? | MAJOR |
| Balance | Does any category, author group or venue dominate without a stated reason? | MAJOR |
| Calibration | Does every comparison word rest on a comparison the survey made? | MAJOR |
| Weaving | Are works compared in sentences rather than listed? | MAJOR |
| Open problems | Does each follow from the analysis, and is it specific? | MAJOR |
| Visuals | Referenced in text, sourced, readable, labelled with taxonomy names? | MINOR |
| Language | Consistent terminology, defined acronyms, no filler? | MINOR |

CRITICAL blocks delivery. MAJOR gets a fix or an explicit note to the author.

## 3. Reading survey_check.py output

| Signal | Meaning | Typical action |
|---|---|---|
| cited but not in bib | Broken or missing entry | Add a verified entry or remove the claim |
| in bib never cited | Orphan | Cite where relevant or delete |
| sections below minimum | Thin evidence in a long section | Add verified sources or shorten the section |
| runs of 3+ uncited sentences | Unsupported claims | Cite, rephrase as the author's own definition, or cut |
| recent share | Window coverage | Compare with the stated time window; a low share is fine for foundations if stated |
| top first authors | Concentration | Look for missing groups; mention if the field is concentrated |
| duplicate titles | Duplicate entries or versions | Merge to the published version |
| entries missing fields | Incomplete metadata | Repair from the source page |

The script uses the `.bib` as written; it cannot know whether a reference
exists. Send the file to `citation-checker` for that.

## 4. Issue ledger conventions

`issues.csv` rows move `TODO`, `DOING`, `DONE`, or `SKIP` with a note. A
Writing row is `DONE` when its section meets the acceptance text and
`Verified_Citations` equals the number of unique verified keys in that section.
The refinement row (language and rhythm) starts after all Writing rows are done.
Validate after every structural change: `python scripts/survey_scaffold.py validate issues.csv`.

## 5. Delivery checks

- Build is clean with `latex-toolkit`; page count of main text within the venue's limit (ask `venue-compliance` for the rule).
- All figures and tables referenced; no unresolved `?` references.
- Search record and screening counts appear in the manuscript.
- Acknowledge any use of AI assistance as the target venue requires.
- Keep `plan.md`, notes and the screening log with the project as the audit trail.
