# Provenance: ai-figure-pipeline

## Sources

| Project | Path | Used for |
|---|---|---|
| academic-figure-skills (manifest v4.4.0) | `fig-analyze/` (SKILL.md, references, `scripts/extract_pdf_figures.py`) | Stage 1 analyze |
| academic-figure-skills | `fig-draw/` (SKILL.md, references, styles, previews, prompts/figure-worker.md, json-schema.md, figure-spec.schema.json, validators) | Stage 2 draw |
| academic-figure-skills | `fig-pptx/` (SKILL.md, references/layers.md, six scripts) | Stage 3 pptx |
| academic-figure-skills | `tests/`, `docs/prompts/*.spec.json` | ported tests, two example specs |

## Taken

- The three-stage design and the artifacts FigurePlan@1, FigureSpec@1, RenderAudit@2, with their
  schema, validators, style catalog, palettes, prompt-compilation references and render-audit protocol.
- The six style previews (`references/previews/`), the style files, and the figure-worker template.
- The pptx four-layer method and its scripts: `probe_palette.py`, `chroma_key.py`, `slice_grid.py`,
  `layout_guard.py`, `compose_pptx.py`, `pick_font.py`.
- `extract_pdf_figures.py` (analyze stage helper).

## Adapted

- Three SKILL.md files merged into one router; stage detail stays in `references/` under prefixed names
  (`analyze-*`, `draw-*`, `pptx-layers.md`); internal cross-references renamed to match.
- `scripts/validate_figure_spec.py`: schema moved to `assets/figure-spec.schema.json`, path updated.
- `scripts/pick_font.py`: no longer runs `sudo apt-get install`; it prints an install suggestion and
  exits. Added Windows font lookup (registry) and Windows font families. The `fc-list` path is kept for
  Linux and macOS.
- `references/pptx-layers.md`: the sentence about auto-installing Comic Neue now describes the new behavior.
- Example specs: the original author's machine paths replaced with a `<WORKSPACE>` placeholder.
- Tests ported to the new layout (`tests/`): paths fixed, POSIX `/tmp` paths replaced by the system temp
  directory so they run on Windows, the repo-pack tests dropped, one new test that validates both example specs.
- Added `references/draw-artifacts.md` (the three artifact definitions, taken out of the original SKILL.md).
- Added an explicit consent rule before anything leaves the machine, AI-generation labelling, and routing to
  sibling skills.

## Omitted (with reason)

- `fig-draw/scripts/clean_image_metadata.py` and the "sanitize before delivery" step: it re-encodes the image to
  strip C2PA/EXIF/XMP provenance markers. Removing provenance of AI-generated figures conflicts with this
  project's rule that AI figures are labelled; the skill now says not to strip them. The author can remove
  personal-information fields by hand if needed.
- `docs/` (styles essay, references, 3.9 MB of gallery images), `examples/benchmarks` (repository-benchmark
  fixtures), `scripts/` of the source repo (benchmark fetch/run, pack validator), README, CHANGELOG,
  CONTRIBUTING, manifest.json, and the source's pack-level tests.
- Four of the six prompt example specs (kept two: one `classic-technical`, one `pastel-airy-ui`).

## Original

The merged SKILL.md text, the consent and labelling rules, and `draw-artifacts.md` wording around the schemas.
