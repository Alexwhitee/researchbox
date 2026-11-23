# Provenance: thesis-literature

## Sources (both read-only, merged here)

| Project | Path | Role |
|---|---|---|
| vibe-thesis-skills | `skills/literature/` (SKILL.md, 10 references, 3 scripts) plus the repo README / agents.md for its placeholders and integrity paragraph | Chinese thesis literature chain: retrieval, reading and review, `\cite` insertion, BibTeX generation, dedupe, Zotero Local API scripts |
| academic-writing-skills | `academic-writing-skills/bib-search-citation/` (SKILL.md, 3 references, 3 examples, `search_bib.py`, `preview_bib_search.py`, 42 tests, fixtures) | Offline `.bib` search with filters, JSON output, cite snippets, `--claim` |

## How the two were merged

- **Overlap (local retrieval)**: kept `bib-search-citation`'s `search_bib.py` as the retrieval engine (parsing,
  filters, scoring, JSON contract, tests). The original `literature` had no offline search, only Zotero API search.
- **Different, so both kept**: Zotero Local API scripts (`zotero_searcher.py`, `zotero_export_bibtex.py`) from
  `literature`; offline search from `bib-search-citation`. SKILL.md routes by situation (Zotero running or not).
- **From `literature`**: reading/review templates, rewriting workflow, citation formats and examples, BibTeX types,
  abbreviation rules, conversion examples, multi-source retrieval, non-Zotero guide. Chinese text unchanged except where noted below.
- **From `bib-search-citation`**: query syntax, search planning, limitations (kept in English), the three examples
  merged into `references/search-examples.md`, test suite and fixtures.

## Changes to carried-over code

- `search_bib.py`: `--claim` now also reports Chinese character-bigram overlap (`cjk_bigram_overlap`,
  `shared_cjk_bigrams`) because whitespace tokenization gave `relevance: 0.0` for any Chinese claim. Additive only;
  the 42 original tests still pass.
- `dedupe_bibtex.py`: rewritten on the same idea. Now keeps `@string`/`@preamble`, matches DOI **or** title+year
  (the original used DOI only when present, so a DOI-less duplicate of a DOI entry survived), strips braces and
  LaTeX commands from titles, lists every drop with its reason, warns on reused citekeys, `--dry-run` no longer needs `-o`.
- `zotero_searcher.py` / `zotero_export_bibtex.py`: replaced the `requests` dependency with stdlib `urllib`
  (`zotero_http.py`), clear exit-1 message when Zotero is unreachable, creator names built from `lastName`/`firstName`
  (the original printed "Unknown Author" for every person), relative `--bib-path` works, scripts add their own directory
  to `sys.path` so they run under `python -I`. The hard-coded keyword map in `expand_keywords` (a few topic-specific
  Chinese terms) was replaced by a user-supplied `--also` list.

## Changes to carried-over text

- Removed repo-root README links and `{{THESIS_DIR}}` / `{{DRAFT_DIR}}` placeholders; the directory convention and the
  academic-integrity paragraph are inlined in SKILL.md.
- Retargeted skill names: `literature` -> `thesis-literature`; `systematic-review-lite` -> `sr-screener`;
  `pdf` / `docx` skills -> "PDF tool in the environment" / `paper-format-agent`.
- `non-zotero-bibliography.md` rewritten; ToC added to the seven references over 100 lines.
- Notes added at the top of `bibtex-types.md`, `conversion-examples.md`, `abbreviation-rules.md` pointing to the new
  `bibtex-conventions.md` (their `author` examples use the rendered-string form that BibTeX cannot sort).

## Original

`references/bibtex-conventions.md`, `references/claim-support-lookup.md`, `tests/test_merged_scripts.py`,
`assets/example/*.bib`, `scripts/zotero_http.py`, and the SKILL.md body.

## Left out

- `systematic-review-lite` (the thesis project routes screening and PRISMA to the paper project's `sr-screener`).
- `bib-search-citation`: the `evals/` folder, its `agents/openai.yaml`, Typst-specific wording, and the `uv`-based invocation.
- `literature`'s keyword map for one specific thesis topic.

## Not verified

- The two Zotero scripts were never run against a live Zotero (none available). Tested: failure path (unreachable
  server exits 1 with a hint, writes no file), `parse_results`, and `append_unique_bibtex`.

## Chain integration (2026-11)

- Added Overview. Online retrieval now routes to literature-search and review writing from a candidate pool to literature-review-zh; citation-checker added as the quick screen for review sentences. deep-research stays for English survey-grade reports.
