# Provenance: drawio-figures

## Sources

| Project | Path | Used for |
|---|---|---|
| thesis-figure-skill | `skills/thesis-figure-skill/references/drawio-modes.md` (560 lines) | palette schemes, layout modes A to F, complexity bar, visual-flourish library, XML skeleton, style cheat sheet, delivery, scoring, connector rules, validation steps, checklists |
| thesis-figure-skill | `skills/thesis-figure-skill/SKILL.md` (draw.io lines: tool choice TikZ vs draw.io, delivery commands) | the choice rule and the export route |
| thesis-figure-skill | `examples/03_layered_roadmap.png`, `04_sidebar_center.png` | reference result images |

## Taken

`references/` are five files assembled from line ranges of `drawio-modes.md`, content unchanged, each with a title and table of contents: `palette-and-styles.md`, `layout-modes.md`, `html-svg-preview.md`, `delivery-and-scoring.md`, `connectors-and-validation.md`. Edits: `python3` to `python`, and the reference-image path updated to `assets/examples/03_layered_roadmap.png`.

## Original

- `SKILL.md`.
- `scripts/validate_drawio.py` (stdlib XML validator implementing the source's manual validation list: well-formedness, unique ids, dangling parent/source/target, sibling overlap, text overflow estimate, z-order of backgrounds, near-horizontal edges, group gaps, font size).
- `scripts/export_preview.py` (draw.io CLI to PDF to PNG route from the source, with explicit failure when the tools are missing).
- `assets/examples/minimal-roadmap.drawio` and `broken-sample.drawio`, `tests/`.

## Omitted

The TikZ half of thesis-figure-skill (moved to `tikz-figures`) and the source's `xmllint` step (replaced by `validate_drawio.py`, because xmllint is not available by default on Windows).

## Known gap in the source material

The source's modes A to F are described largely as HTML/CSS/SVG previews, while the deliverable is `.drawio` XML. Only mode F has XML guidance beyond style snippets. This skill keeps that material in `references/html-svg-preview.md` as optional, and does not claim that modes A to E have XML-ready templates.

## Not tested

The draw.io desktop CLI and `pdftoppm` were not installed, so `export_preview.py` was tested only on its missing-tool path and no sample was rendered. The validator was tested on a hand-written clean sample, a deliberately broken sample, and synthetic inputs (malformed XML, wrong root, compressed diagram, dangling parent, zero-size vertex, container child, CJK label width). Whether `minimal-roadmap.drawio` renders well in draw.io was **not** checked visually.


## Merged skill: drawio-reconstruction

Merged into `drawio-figures` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `drawio-reconstruction`.

## Provenance: drawio-reconstruction

### Sources

| Project | Path | License |
|---|---|---|
| Supervisor-Skills (HKUSTDial), which in turn adapts `sxy1499894281/drawio-reconstruction-skill` | `skills/drawio-reconstruction/` | MIT (bundled `LICENSE`); project license CC BY-NC-SA 4.0 |

### What was taken

Everything under this directory, unchanged: SKILL.md body, README files, helper scripts, example and case assets.

### Local changes

- Frontmatter: added `metadata.stage`; `license` set to MIT to match the bundled `LICENSE`.
- No change to scripts or assets.

### Not included

Nothing omitted.


## Merged skill: svg-flowchart

Merged into `drawio-figures` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `svg-flowchart`.

## Provenance: svg-flowchart

### Sources

| Project | Path |
|---|---|
| vibe-thesis-skills | `skills/svg-flowchart/` (SKILL.md, examples.md, scripts/), plus the repo README for the directory placeholders |

### Taken

SKILL.md body (drawing rules, steps, output template), `render_flowchart.py`, `validate_flowchart_style.py`, `svg2pdf.py` and `examples.md` (now `references/examples.md`), unchanged in logic.

### Changed

- Frontmatter: description rewritten (English with Chinese triggers, routing to `figure-designer` and `drawio-reconstruction`), `metadata.stage: figure`.
- Removed `{{THESIS_DIR}}`, `{{SKILLS_ROOT}}` and repo-root README links; added an inline 目录约定 and 学术诚信 paragraph.
- `batch_svg2pdf_flows.bat`: no longer assumes a `.cursor` layout and a fixed `论文章节` path; takes the SVG directory as an argument; ASCII-only text (the original broke under cmd).
- Added `references/spec-format.md` (JSON spec fields, derived from the script).

### Omitted

The skill README (content folded into SKILL.md) and the LICENSE copy. The source's related-skill note on `systematic-review-lite` was dropped.

### Chain integration (2026-11)

- Added an Overview section.
- When NOT to use: TikZ or draw.io figures route through presentation-pipeline.
