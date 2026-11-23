# Provenance: data-plotting

## Sources
- `图表工具/scipilot-figure-skill`: SKILL.md workflow and principles, 6 scripts, 7 references.
- `图表工具/paper-plot-skills/plot-from-data`: 8 style scripts and 8 style parameter files, now in `assets/styles/`.

## Taken
Scripts and references copied; text of the SKILL.md condensed from the source and merged (profiling and error blocking first, styles as templates).

## Adapted
- `scipilot-figure-skill` renamed to `data-plotting` in script banners and references.
- Style scripts: hard-coded `/Users/bytedance/...` output paths replaced by `./`; `text.usetex` now enabled only when `latex` is found.
- Added the rule that the scripts' example numbers are layout demos only.

## Omitted
- `paper-plot-skills/originals/` and `repro/` PNGs (4 MB of example images), the README with the style gallery.
- `fig-analyze` from academic-figure-skills: it analyses repositories and architecture figures, not data.

## Duplicate
`assets/styles/` is duplicated in `plot-from-image/assets/styles/` so each skill folder is self-contained.

## Chain integration (2026-11)

- Description trigger 论文配图 -> 论文数据图.


## Merged skill: plot-from-image

Merged into `data-plotting` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `plot-from-image`.

## Provenance: plot-from-image

### Sources
- `图表工具/paper-plot-skills/plot-from-image`: SKILL.md, `reproduction_guide.md`, `classwise_iou_table.py`.
- `图表工具/paper-plot-skills/plot-from-data`: 8 style scripts and parameter files (copied into `assets/styles/`).

### Adapted
Output paths made relative; `text.usetex` conditional on `latex` being installed; added data-source and no-passing-off rules.

### Omitted
`originals/` and `repro/` example PNGs, so the 9 reference reproductions are not shipped.

### Duplicate
`assets/styles/` mirrors `data-plotting/assets/styles/` (registered in scripts/check_shared_sync.py).

### Chain integration (2026-11)

- Description trigger 复现这个图 changed to 复刻这个图, for the same reason.
