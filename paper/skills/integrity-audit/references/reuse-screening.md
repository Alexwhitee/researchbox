# Text reuse and self-plagiarism screening

## Table of contents

1. What this is and is not
2. Inputs
3. Procedure
4. Grading a match
5. Self-reuse
6. Reporting

## 1. What this is and is not

A heuristic screen for unmarked verbatim or near-verbatim reuse, before a
publisher's own similarity checker does it for you. It is not a plagiarism
determination, and public web search is not a substitute for a professional
similarity service. Report signals; the author decides.

## 2. Inputs

- the draft;
- text of the author's earlier papers and theses (the author supplies them);
- source texts the draft leans on (the same files used for claim alignment);
- optionally, text the author knows was drafted from a template or earlier grant.

Without comparison texts only the characteristic-sentence web search below is
possible, and its weakness should be stated in the report.

## 3. Procedure

1. Run `python scripts/integrity_tools.py reuse draft.tex --against earlier.tex
   source1.txt`. It normalises LaTeX, drops citations, and reports runs of at
   least 12 shared words (tune with `--n` and `--min-run`).
2. For paragraphs the script cannot cover, pick one or two characteristic
   sentences per paragraph (specific data, proper nouns, unusual phrasing, never
   generic boilerplate) and search them as quoted 8 to 12 word strings, then
   again without quotes for paraphrase.
3. Prioritise related work, background, and discussion, which are the usual
   homes of copied text, and cover at least one paragraph from each major section.
   After revision, check every paragraph that was added or heavily edited.

## 4. Grading a match

| Grade | Meaning | Action |
|---|---|---|
| original | nothing similar found | none |
| common knowledge | standard fact stated in many places | none |
| paraphrase | same idea, clearly different wording, cited | none |
| close match | structure kept, synonyms swapped | rewrite and cite |
| verbatim | 20 or more identical words, no quotation marks | quote, or rewrite and cite |

Standard procedure descriptions (dataset splits, protocol steps) may legitimately
match; note them and recommend citing.

## 5. Self-reuse

| Situation | Reading |
|---|---|
| cites earlier work and restates in new words | normal |
| cites earlier work but copies its text verbatim | self-plagiarism risk even with the citation |
| near-identical text, earlier work not cited | self-plagiarism: hides the relationship |
| reuses earlier data and re-analyses, stated clearly | legitimate secondary analysis |
| reuses a standard method description | gray area; cite and shorten |

Text from the author's own thesis or preprint reused in a paper is common and
often allowed by venue policy, but the policy is the venue's to state: tell the
author to check it.

## 6. Reporting

List each run with draft location, other location, word count, and a one-line
reading from the table above. A clean screen states what was compared and what
was not. Do not name a motive.
