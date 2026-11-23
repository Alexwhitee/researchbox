# Provenance: latex-thesis-zh

## Sources
| Project | Path |
|---|---|
| academic-writing-skills (bahayonghang) | `academic-writing-skills/latex-thesis-zh/` and its tests in `tests/skills/latex_thesis_zh/`, fixtures in `tests/fixtures/` |

## Taken
The whole skill directory: SKILL.md, 30 scripts, references, templates (thuthesis, pkuthss, generic, yanshan), examples, evals and fixtures, `agents/openai.yaml`. Scripts are byte-identical to the source.

## Adapted
- Frontmatter: `description` rewritten (English + Chinese trigger phrases, routes to this project's sibling skills), `metadata.stage: format` added, `allowed-tools` changed from `Bash(uv *)` to `Bash(python *)`; the source `when_to_use`, `argument-hint` and tags are kept.
- Commands: `uv run python` replaced by `python` everywhere in docs and the SKILL.md router (the scripts need no uv).
- Pointers to siblings that are not in this project were remapped: `latex-paper-en` -> `latex-toolkit`, `paper-audit` -> `thesis-reviewer` / `review-simulator`, `bib-search-citation` -> `thesis-literature`; install-path hints (`~/.claude/skills/...`) removed.
- A `## 目录` table of contents was added to 22 long reference files (project lint rule). No other text changed.
- `requirements.txt` added (all dependencies are optional).
- Tests: copied to `tests/` with a path shim (`tests/support/paths.py`) and a `conftest.py`. `test_deai_density.py` was dropped (it needs the English paper skill); 7 tests that compare against the upstream repo's `docs/` mirrors, `.trellis` specs or `git diff` are skipped by the conftest. Remaining: 1118 pass.

## Overlap with other skills (kept, not removed)
Own `compile.py` and bibliography scripts remain; for English papers use `latex-toolkit`, for bib audit of paper repos `reference-verifier`.

## Not included
The source bundle's docs/, archive/, `.trellis/`, CI, package.json, and the sibling skills (latex-paper-en, typst-paper, paper-audit, paper-writing-studio, cover-letter, bib-search-citation).

## Chain integration (2026-11)

- Do Not Use: added the boundary against thesis-polish-zh, chapter-structure-refactor and thesis-literature. Modules and scripts are unchanged.
