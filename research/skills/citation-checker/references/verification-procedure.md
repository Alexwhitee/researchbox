# Verification procedure

## Table of contents

1. Inputs and modes
2. Source tiers and routing
3. Per-entry order of operations
4. Batch strategy
5. Non-article and non-English sources
6. Report template
7. Safe-fix policy

## 1. Inputs and modes

| Input | Handling |
|---|---|
| `.bib` file | Run the script directly |
| `.bib` plus `.tex` | Add `--tex` to get cited-but-missing and uncited keys |
| Numbered reference list in a document | Reconstruct entries, mark them `reconstructed`, then proceed. Never present reconstructed metadata as the author's own |
| One pasted citation | Treat as a one-entry audit: identifiers first, then title search |

Network available: run `--online`. Network blocked: run offline, report
every entry as at most `offline-clean`, and tell the author which entries
still need a manual lookup.

## 2. Source tiers and routing

Prefer a source that is authoritative for the entry's kind. Never accept a
single aggregator snippet as proof.

| Tier | Sources | Use |
|---|---|---|
| T1, structured API | Crossref (DOI-registered works), arXiv API (preprints), publisher landing page reached from the DOI | Primary verification; the script uses the first two |
| T1, venue indexes | DBLP, ACL Anthology, OpenReview, CVF open access, PMLR, NeurIPS proceedings | Conference papers and anything without a DOI |
| T2, aggregators | Semantic Scholar, Google Scholar, publisher search | Locate a candidate; confirm on a T1 page |
| T3, unstructured web | General search results, PDFs on personal pages | Last resort; mark as lower confidence |

Routing by identifier:

- DOI: Crossref record, compare fields.
- arXiv id: arXiv API, compare fields, read `journal_ref` and `doi` for a
  published version.
- Neither: title plus first author plus year against a venue index, then
  Crossref title search.

## 3. Per-entry order of operations

1. Hygiene, offline. A malformed DOI or arXiv id is reported before any call.
2. Cheapest decisive check first: the DOI. A DOI that resolves to a different
   paper is the most common single error in LLM-drafted bibliographies.
3. Field comparison against the record: title, author count and order,
   year, volume, pages.
4. Preprint-to-published check.
5. Only then apply judgment to anything the script marked `check`.

Stop early on a decisive failure; the remaining fields of a wrong paper are
meaningless.

## 4. Batch strategy

- The script rate-limits itself (arXiv requests batched, short pause between
  Crossref calls). Do not run several copies in parallel.
- For lists over about 80 entries, use `--keys` to resume on the entries that
  did not complete, instead of rerunning everything.
- If subagents are available and the manual lookups are many, split the
  `unverifiable` list into groups; each lookup must still open a source page.
- Optional: pass `--mailto` with a contact address the user chooses, to use
  Crossref's polite pool. Never add a contact address on the user's behalf.

## 5. Non-article and non-English sources

- Books, theses, reports, standards, datasets, software: expect
  `V-NOT-FOUND`. Verify that the item exists and the publisher or institution
  page matches title, author and year. Add `url` and `urldate` where the
  style requires.
- Datasets and software with a DOI (Zenodo, DataCite) will 404 on Crossref;
  resolve at `https://doi.org/`.
- Chinese-language references: DOIs are often CNKI-registered. Check CNKI or
  Wanfang by hand, compare the characters of the author names (look-alike
  characters are a common typo), and keep the original-language title.
- Web pages: confirm the page loads and carries the cited content; record the
  access date.

## 6. Report template

```text
Reference audit: <file>, <N> entries, mode <online|offline>
verified <a> | check <b> | fix <c> | unverifiable <d> | offline-clean <e>

FIX
<key>  (<type>)
  problem   : <code>, <one line>
  entry     : <value in the bib>
  source    : <value in the record>  [<source name and URL>]
  proposal  : <exact replacement or "remove">

CHECK
<key>: <code>, <one line>, <suggested decision>

UNVERIFIABLE
<key>: searched <sources>; no record found; <what the author should do>

CROSS-CHECK
cited but missing: <keys>   in bib but uncited: <keys>
```

Counts must add up to the number of entries. If the online run was partial,
say how many entries were never checked.

## 7. Safe-fix policy

1. Never edit the author's `.bib` in place without approval. Produce a patch
   (a list of replacements or a unified diff) the author can review.
2. A fix needs evidence from a source that was actually opened. Cite it in the
   proposal.
3. If two sources disagree, report both and recommend the publisher page.
4. Do not "complete" a missing field by inference. An empty field is better
   than a plausible wrong one.
5. Never change the citation key without updating every `\cite` that uses it,
   and say that you did.
6. If an entry cannot be verified and the claim it supports matters, ask the
   author for the PDF or a link instead of guessing.
7. Removing a likely fabricated citation changes the argument; flag the
   sentence it supported so the author can re-source or drop the claim.
8. After applying approved fixes, rerun the script and report the new counts.
