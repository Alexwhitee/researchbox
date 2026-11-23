# Conflict taxonomy

## Table of contents

1. How to read this file
2. Critical conflicts
3. Warnings
4. Informational
5. Settling evidence by conflict
6. Known false alarms

## 1. How to read this file

Codes match the `code` field in `bibcheck.py` output. `H-` codes are offline
hygiene findings, `V-` codes come from a source comparison. Severity decides
the entry status: any critical gives `fix`, otherwise any warning gives
`check`.

Tolerances the script applies: title similarity below 0.60 is a different
paper, 0.60 to 0.93 is a wording difference to eyeball; first pages differing
by 5 or more is critical, 1 to 4 is a warning; a year within one of the
record's dates is a warning, further is critical.

## 2. Critical conflicts

| Code | What it means | Typical cause |
|---|---|---|
| `V-DOI-WRONG-PAPER` | DOI resolves, but to a different work (title similarity under 0.60) | One digit mistyped; DOI copied from a neighbouring entry; hallucinated DOI |
| `V-DOI-404` | DOI not registered with Crossref | Typo, invented DOI, or a non-Crossref registry |
| `V-AUTHOR-FIRST` | First author's surname differs from the record | Hallucinated authorship; wrong paper's authors pasted in |
| `V-AUTHOR-ORDER` | Same surnames, different order | Manual reordering; export tool error |
| `V-AUTHOR-MISSING` | Entry lists fewer authors than the record and does not end with `and others` | Truncated list copied from a search page |
| `V-PAGES` | First page or article number differs by 5 or more, or letters differ | Preprint pages, previous entry's pages, T/7 or l/1 confusion in article numbers |
| `V-YEAR` | Year matches none of the record's dates | Wrong paper, proceedings year vs conference year |
| `V-ARXIV-META` | arXiv id points to a paper with a different title | Id typo; id of a related paper |
| `V-ARXIV-404` | arXiv id does not exist | Id typo or invented |
| `H-DUP-KEY` | Same key twice; BibTeX silently uses one | Merging two bib files |
| `H-BAD-DOI`, `H-BAD-ARXIV` | Identifier format is invalid | Truncated or placeholder id |
| `H-MISSING-FIELD` on author/title | Entry cannot be rendered correctly | Incomplete export |

## 3. Warnings

| Code | What it means | Default action |
|---|---|---|
| `V-NOT-FOUND` | No record with a matching title in Crossref | Search venue, DBLP, arXiv. If nothing exists after a real search, the citation is likely fabricated: remove or replace |
| `V-TITLE` | Title similarity 0.60 to 0.93 | Compare by eye; subtitle, hyphenation or capitalisation differences are usually fine |
| `V-VOLUME` | Volume differs | Prefer the record; check Early Access to final-issue drift |
| `V-AUTHOR-EXTRA` | Entry has more authors than the record | Check for a co-author added from a different version |
| `V-YEAR-ONLINE-VS-VOLUME` | Entry year equals the online date, volume year differs | Use the volume year unless the venue style says otherwise |
| `V-PREPRINT-PUBLISHED` | A preprint has a published version | Propose the published citation; author decides |
| `H-DUP-DOI`, `H-DUP-TITLE` | Likely the same work under two keys | Merge; keep one key and update `\cite` calls |
| `H-ETAL`, `H-AUTHOR-SEP` | Author field will render wrongly | Use `and others`; separate with `and` |
| `H-PLACEHOLDER`, `H-YEAR`, `H-COMMENT-IN-ENTRY` | Unfinished or corrupting entry | Fill in or delete |

## 4. Informational

`H-DOI-FORM` (URL instead of bare DOI), `H-PAGES-DASH` (single hyphen),
`H-CASE-PROTECT` (acronyms to brace), `H-ARXIV-AS-JOURNAL` (add `eprint` and
`archivePrefix`), `H-KEY-STYLE`, `V-FOUND-NO-DOI` (a DOI is available; add it
once other fields agree), `V-NETWORK` (an API call failed; entry unchecked).

## 5. Settling evidence by conflict

| Conflict | Evidence that settles it |
|---|---|
| Wrong paper behind a DOI | Publisher landing page for the DOI shows the title and authors; compare with the entry's intended paper found by title search |
| First author | Publisher or proceedings page author list, not an aggregator |
| Page drift | Proceedings or journal table of contents; for IEEE Early Access, the current Crossref record |
| Year | The volume or proceedings year; for conferences, the year the conference was held |
| Missing authors | Publisher author list; for very long lists, `and others` after the first several is acceptable if the style allows it |
| Preprint vs published | Crossref `is-preprint-of` relation, arXiv `journal_ref` and DOI fields, or the publisher page |
| Nonexistent paper | Title search on publisher, DBLP or ACL Anthology, OpenReview, arXiv, and Semantic Scholar, all returning nothing. Say which you searched |

## 6. Known false alarms

- Crossref 404 for pre-2000 IEEE items, Chinese journals (CNKI DOIs),
  arXiv-issued and Zenodo DOIs (DataCite). Check the resolver at
  `https://doi.org/<doi>` by hand.
- Double surnames and particles (`van der`, `de la`, Spanish and Portuguese
  compound surnames): compare with the record's family name, not the last
  token.
- Corporate authors should be braced, `{OpenAI}`, or the first author check
  will misfire.
- Conference papers whose proceedings year and conference year differ.
- Titles that changed between preprint and camera-ready. Similarity under
  0.93 on a preprint-to-published pair is expected.
- Books and technical reports: Crossref often has no record. `V-NOT-FOUND`
  there is not evidence of fabrication; open the publisher or institution page.
