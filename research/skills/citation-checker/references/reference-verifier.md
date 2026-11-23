# Reference Verifier

> Merged skill. This file was the `SKILL.md` of `reference-verifier` before it was merged into `citation-checker`.
> Paths such as scripts/, references/ and assets/ are relative to the `citation-checker` skill root.
> Original trigger: Audits a finished BibTeX file or reference list entry by entry: offline hygiene checks, then field-level cross-checks of author, title, year, volume, pages, DOI and arXiv id against Crossref and arXiv. Classifies conflicts, reports each entry as verified, check, fix or unverifiable, and proposes corrections without silently editing. Use when the user asks to 'verify references', 'check the bib file', 'find fake citations', 'audit citations before submission', or a reviewer flags a wrong citation.

## Contents

- Overview
- When to use
- When NOT to use
- Core procedure
- Output
- Boundaries


## Overview

`paper-writer` defends against invented citations while prose is being
written. This skill audits the bibliography after the fact: a `.bib` file, a
numbered reference list, or a single pasted citation. It answers two
questions per entry: does the work exist, and does every field match the
published record. It also enforces BibTeX hygiene so the list compiles and
renders cleanly.

The bundled script `scripts/bibcheck.py` does the mechanical part (parsing,
hygiene, duplicate detection, Crossref and arXiv comparison) and never edits
the file. The agent does the judgment part: resolving conflicts, searching
for entries the APIs cannot see, and writing the proposal list.

Details: references/verification-procedure.md for the full step order.

## When to use

- Final check before submission or camera-ready.
- A reviewer or co-author says a citation is wrong or does not exist.
- Migrating a `.bib` from an older project or a shared lab file.
- A draft came from an LLM and the references were never opened.

## When NOT to use

- Finding new references for a topic. Use `literature-review-zh` (deep research mode).
- Writing prose with citations. Use `paper-writer`, which calls the same
  discipline during drafting.
- Judging whether a citation supports the sentence it is attached to. That is
  a content check inside `review-simulator` (manuscript check mode) and `review-simulator`.
- Fixing journal-specific reference style (numeric vs author-year, `.bst`).
  Use `venue-compliance` for the venue rule and `latex-toolkit` for the build.

## Core procedure

1. **Locate the input.** `.bib` path, optional `.tex` files, target venue.
   A reference list without a `.bib` is first converted to entries by hand;
   mark entries you had to reconstruct.
2. **Run offline first.**
   `python scripts/bibcheck.py refs.bib --tex main.tex sections/*.tex`.
   Resolve `critical` hygiene findings (duplicate keys, bad DOI, missing
   author or title) with the author before spending network calls.
3. **Run online if the network is available.**
   `python scripts/bibcheck.py refs.bib --online --out report.md`.
   Use `--format json` when the result feeds another step. If the run
   reports the network is unreachable, say so in the delivery note and treat
   every entry as `offline-clean` at best, never `verified`.
4. **Resolve what the script cannot.** For each `unverifiable` or
   `V-DOI-404` entry, search by exact title, then by first author plus
   venue and year, in order: publisher page, DBLP or ACL Anthology or
   OpenReview, arXiv, Semantic Scholar. Open the page; a search snippet is
   not evidence.
5. **Classify each conflict** with the taxonomy.
   Details: references/conflict-taxonomy.md for codes, severity and the
   evidence that settles each one.
6. **Write the report** in the format below. Propose fixes with the source
   that supports them. Never apply a fix the evidence does not settle.
7. **Apply fixes only on author approval**, as a patch the author can diff,
   never as a silent rewrite. After applying, rerun the script and confirm
   the entry moved to `verified`.

## Output

Per-entry status, in this order of attention:

| Status | Meaning |
|---|---|
| `fix` | At least one critical conflict: wrong or nonexistent paper, wrong DOI, wrong first author, missing authors, page or year mismatch beyond tolerance |
| `check` | Warnings only: volume or year-convention differences, preprint with a published version, near-duplicate |
| `unverifiable` | No source found. Never write "verified". Say whether you searched and where |
| `verified` | At least one authoritative source agrees on every checked field |
| `offline-clean` | No hygiene problem, but no online check was possible |

Report layout: counts, then `fix`, `check`, `unverifiable`, each entry with
the entry value, the source value, the source name, and a proposal. Close
with the LaTeX cross-check (cited but missing, in bib but uncited).

Details: references/bibtex-hygiene.md for entry types, required fields, key
format and escaping rules the hygiene pass enforces.

## Boundaries

- Metadata match is not endorsement. A real paper can still be cited for a
  claim it does not make.
- Do not invent an identifier. If a DOI is missing and the record cannot be
  found with certainty, leave the field empty and say so.
- A 404 from Crossref is a lead, not a verdict: arXiv, Zenodo, many
  pre-2000 IEEE items and Chinese journals are not in Crossref.
- Do not paste the author's unpublished titles or manuscript text into any
  external service. The script sends only titles, DOIs and surnames of the
  entries being checked, with a generic client name.
- Preprint versus published: recommend the published version, but let the
  author decide when the claim depends on the preprint.
- Never fabricate "verified" for an entry the tools could not reach.
