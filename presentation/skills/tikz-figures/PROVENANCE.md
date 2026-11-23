# Provenance: tikz-figures

## Sources

| Project | Path | Used for |
|---|---|---|
| opentikz | `skills/using-opentikz/SKILL.md`, `catalog.json`, `meta.schema.json`, `templates/` (9), `icons/` (61), `examples/` (3), `reference/` (palette, annotations, layout cheatsheets), `docs/DESIGN_GUIDE.md` | the library-reuse workflow (modes, `edit_contract`, hard rules for icons and padding), plus the library itself under `assets/library/` |
| thesis-figure-skill | `skills/thesis-figure-skill/SKILL.md` (754 lines), `references/*.md`, `references/*.py`, `references/tikz-snippets/` (21 snippets, 6 skeletons, previews, composition rules), `references/tikz-template.tex` | the design workflow, snippet and skeleton library, checkers and path router |
| thesis-figure-skill | `skills/tikz-figure-code/` (`SKILL.md`, `references/by-construction.md`, `hard-constraints.md`, `lint.sh`, `examples/` BAD vs GOOD) | the by-construction writing discipline, the 8 hard constraints, the lint entry point, the edit-safety proof example |

## Taken

- Library: `assets/library/` is the OpenTikZ catalog (73 items), templates, icons, examples and reference cheatsheets, unchanged.
- Snippets and skeletons: `assets/snippets/`, `assets/tikz-template.tex`, `assets/by-construction-examples/`, unchanged.
- Reference documents in `references/` are the source documents with these edits only: a table of contents added to files over 100 lines; paths rewritten (`references/tikz-snippets/` to `assets/snippets/`, `*.py` to `scripts/`, `lint.sh` to `scripts/lint.py`); `python3` to `python`; the dependency step in `workflow-detail.md` no longer says "auto pip3 install" (global installs are not allowed here) and its draw.io line points to `drawio-figures`.
- `philosophy.md`, `workflow-detail.md`, `skeleton-intake.md`, `design-principles.md` are line-range extracts of the 754-line thesis-figure-skill SKILL.md, content unchanged, with a title and table of contents added.
- Scripts `tikz-validator.py`, `tikz-design-linter.py`, `pdf-overlap-checker.py`, `dot-to-tikz.py`, `figure-diff.py`, `tikz-path-router.py`: logic unchanged. Added a small shim (UTF-8 console on Windows, `--help` printing the header) to the four scripts that had no argparse, and UTF-8 stdout reconfiguration to the others.

## Adapted

- `scripts/lint.py` is a Python port of `lint.sh` (Windows and Linux): same five steps, adds `--no-compile`, `--engine`, UTF-8 handling, and an explicit "compilation NOT verified" line when no TeX engine is found.
- `scripts/find_library.py` is new: search, `--show` (edit_contract), `--copy` for the catalog.
- `SKILL.md` is a condensed merge of the three sources' entry points.

## Original

`SKILL.md` text, `scripts/find_library.py`, `scripts/lint.py` wrapper logic, `tests/`, `requirements.txt`.

## Omitted

- opentikz: `tools/` (catalog build, site build, preview render, validate; contributor tooling), `skills-demos/`, `assets/` (site images), `docs/` except the design guide, README and contribution files. Mode B of the source SKILL.md (contributing back to the OpenTikZ repo) is therefore not supported here.
- thesis-figure-skill: `references/drawio-modes.md` (moved to `drawio-figures`), `references/eval/` (maintainer regression runner for the source repo), `examples/` PNG gallery, the packaged `.skill` archive, READMEs.

## Not tested

No TeX engine, `pdftoppm`, Graphviz, PyMuPDF or `pathfinding` was installed in the build environment. Tested offline only: `--help` of every script, the static validator on the BAD/GOOD examples and on a planted micro-slope, `lint.py --no-compile` and its failure paths, the library search, `--show` and `--copy`. Compilation, the missing-character gate, `pdf-overlap-checker.py`, `figure-diff.py`, `tikz-path-router.py` and `dot-to-tikz.py` output were **not** exercised. The snippet and skeleton `.tex` files and library templates were not compiled here.

## Chain integration (2026-11)

- Description triggers: 论文配图 -> LaTeX 配图 and 画流程图 -> TikZ 流程图, so the generic phrases belong to the router. When NOT to use: standalone SVG or PDF flowcharts go to svg-flowchart.
