# Claim to source alignment

## Table of contents

1. What is audited
2. Selecting claims
3. Finding the right version
4. Comparing claim and passage
5. Sub-claims and multiple sources
6. Defect types
7. Unreadable sources
8. Ledger columns

## 1. What is audited

Each sentence that leans on a citation: numbers, comparisons, "X shows",
"X causes", "first", "state of the art", definitions attributed to a source,
and method descriptions credited to prior work. The question per sentence is
whether the cited work contains the stated content at the stated strength.

## 2. Selecting claims

Audit every high-impact claim, with no sampling:

- headline: in the abstract or conclusion;
- numerical: statistic, effect size, percentage, threshold;
- causal: "causes", "leads to", "drives";
- methods-critical: a design choice justified by a citation;
- disputed: already hedged or contested in the text.

For the rest, a random 10 percent (at least 3, at most 10) catches drift in
ordinary sentences. A paper with fewer than 10 cited claims is audited in full.
Record the tier in `high_impact` (`Y` or `N`) so coverage is inspectable.

## 3. Finding the right version

Compare with the version the reference entry names (DOI, arXiv id with version,
venue and year), not a nearby one. A preprint can make a claim the published
paper dropped, and the reverse. If the entry fits several versions, do not pick
one: mark `cannot-check`, note `version not identified`, and ask the author which
version the paper cites. Record the version read in `source_version`.

## 4. Comparing claim and passage

Locate the passage first, then compare, in this order:

1. numbers, units, ranges, dates;
2. population, dataset, model class, conditions;
3. method as described versus as attributed;
4. strength: observed, correlated, suggests, shows, proves, causes;
5. scope: the source's own limits stated next to the finding.

A claim that keeps the number but drops the source's condition is a distortion.
Paraphrase that preserves meaning ("about 15 percent" for 15.2) is fine.

Judge from the passage, not from what you remember the paper says. Quote the
passage in `evidence_quote` and give a location (section, page, table) in
`evidence_pointer`. The validator can confirm the quote appears verbatim in a
text file you save under `sources/`.

## 5. Sub-claims and multiple sources

Split a compound claim ("X rose and the effect held across Y") into atomic
sub-claims and judge each. Some backed and some not is `partial`: list the
sub-claims in `notes`. Never collapse it to supported.

When one sentence cites several works, check each against the part it is cited
for. The claim's verdict is the worst of the parts, in this order:
`unsupported`, `cannot-check`, `partial`, `supported`. One unreadable source never
hides a distortion found in another.

## 6. Defect types

Name the defect in `notes` so the fix is obvious:

| Defect | Example |
|---|---|
| source mismatch | source studied a different population or method |
| strength inflation | "shows" or "causes" where the source says "associated with" |
| condition dropped | caveat, subgroup or regime omitted |
| wrong anchor | right work, but the page or table cited does not contain it |
| number drift | figure altered, rounded the wrong way, or from a different table |
| metadata error | reference is real but authors or year are wrong: send to `citation-checker` |
| nonexistent source | no such work: send to `citation-checker` |

## 7. Unreadable sources

Paywall, a page needing a human check, a refused automated request, or an
unidentifiable version: `cannot-check`, read scope `none`, and ask the author
for the PDF of the cited version. A readable copy of a different version does not
change this. Do not infer support from the abstract for a numeric or causal claim.

## 8. Ledger columns

`claim_id, file, line, section, kind, high_impact, text, cite_keys, read_scope,
source_file, source_version, verdict, evidence_pointer, evidence_quote, notes`.
`kind` is a `|`-joined set from `cited numeric causal strength`. Save each source
passage as a text file in `sources/` and name it in `source_file` to enable the
verbatim quote check.
