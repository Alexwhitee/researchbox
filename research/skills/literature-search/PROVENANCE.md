# Provenance: literature-search

## Sources (read-only; originals untouched)

| Project | Path | Used for |
|---|---|---|
| paper-search-pro v2.5.0 | `3_科研过程/paper-search-pro/` | mode A: scripts (OpenAlex, Semantic Scholar, Crossref, PubMed, arXiv, OpenReview, NSSD, yiigle helpers, federated dedup, discovery curve, journal-rank layer, search-strategy export, PRISMA-S log, agent-mode entry point), `references/`, `tests/` |
| ChineseResearchLaTeX subset, `research-literature-search` | `3_科研过程/ChineseResearchLaTeX-子集/skills/research-literature-search/` | mode B: bundle/manifest runner, schema, canonical dedup, `scripts/pool/`, `references/pool-*.md`, its contract tests |
| scipilot-cite-skill | `3_科研过程/scipilot-cite-skill/` | modes C and D: search, DOI/cross-source verification, hallucination audit, citation formatting and docx/tex insertion, `scripts/cite/`, `assets/format_templates/`, `references/cite-*.md` |
| scholaraio skills `search`, `arxiv`, `explore` | `3_科研过程/scholaraio/.claude/skills/` | ideas only (query routing, arXiv browsing); not copied, because they drive the ScholarAIO CLI/database, which is not part of this project |

## Taken unchanged

paper-search-pro scripts and references except the items listed under "Changed" and "Omitted"; the research-literature-search provider adapters and contract modules; the scipilot-cite scripts and format templates.

## Changed

- `SKILL.md`: new 4-mode router (the source `SKILL.md` was 63 KB / 14 steps); frontmatter, triggers and routing rewritten.
- `scripts/pool_table.py`: **new**. Renders a search bundle as `literature_pool.csv/md` plus the `papers.json` that `scripts/cite/verify_paper.py` and `audit_no_hallucination.py` read, joining `provenance.jsonl` (source and query) and the verification log. This is the bridge between the pool runner and the verification chain.
- `scripts/pool/`: moved the research-literature-search runner here; `manifest.py` reads `config.yaml` from its own directory.
- `scripts/cite/*`: added a `sys.path` line at the top of each script so they run under `python -I` and from any working directory.
- `scripts/cite/verify_paper.py`: (1) `batch` now accepts a `{"papers": [...]}` object as well as a bare list; (2) the DOI check tolerates a one-year gap between the claimed and the Crossref year (a real IEEE paper with an online-first year of 2022 and an issue year of 2023 was rejected `UNVERIFIED` before); the gap is recorded as `year_diff`. Title and first-author checks are unchanged.
- `assets/md_template.md.jinja`: **new**. The source's Markdown report template was not in the bundle we had, so `md_report.py` could not run; this is a fresh template that renders the fields the code and tests expect (title, summary, coverage with method, theme list, per-paper entries, journal-partition and OpenAlex-impact lines, partition footnote).
- `tests/`: replaced literal `python3` with `sys.executable`; removed the tests of the removed HTML renderer and SJR-only helper, and `test_skill_frontmatter.py` (it checked the source skill's own frontmatter); adapted `test_pool_contract.py` paths; added `test_cite_chain.py` (offline, Crossref stubbed).
- `requirements.txt`: added `python-docx` (docx insertion).

## Omitted

- HTML report renderer, its bundled web app and `html_renderer_webartifacts.py`; the legacy SJR-only `sjr_helper.py` (retired in the source too); `.github`, README files, evals, marketing docs, vendored-license text beyond `scripts/vendored/`.
- The scholaraio CLI/database dependence.
- The source's package-wide design notes referenced from its `CLAUDE.md` (they live outside the repo).

## Original

`pool_table.py`, `assets/md_template.md.jinja`, `tests/test_cite_chain.py`, the router `SKILL.md`, this file.

## DeepXiv mode

The optional search and section-reading instructions follow the [DeepXiv SDK 1.2.2 CLI](https://github.com/DeepXiv/deepxiv_sdk/tree/95676a17a732655c73d8b28fd7b0c177485db9e8). The SDK is an optional external tool. ResearchBox serves no SDK credentials or runtime code.
