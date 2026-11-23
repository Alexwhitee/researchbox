# Provenance: beamer-talk

## Sources

| Project | Path | Notes |
|---|---|---|
| beamer-academic | `4_论文汇报展示/beamer-academic/` | SKILL.md (505 lines), references/, scripts/, assets/, examples/transformer |

## Taken

- The pipeline, hard confirmation gate, layout library (`references/layouts.md`, `layout-registry.yaml`), writing-style guide, theme `assets/beamerthemeAcademic.sty`, `assets/config.yaml`, `examples/transformer/`.
- `scripts/extract_figures.py`, `scripts/compile.sh`.

## Adapted

- The 505-line SKILL.md was split: SKILL.md is now a router; the phases moved into `references/materials-and-language.md`, `outline-dialogue.md`, `content-rules.md`, `compile-edit-notes.md` (text unchanged apart from headings and a table of contents).
- `extract_figures.py`: fixed the `\graphicspath{{dir/}}` regex (it stopped at the first `}` and found no figures), read files as UTF-8, UTF-8 stdout, `python` instead of `python3`, prefer `import pymupdf` over the deprecated `fitz` name.
- `references/tex-header.md`: the font block was macOS-only (`Kaiti SC`, `Helvetica`); it now uses `{{CJK_ITALIC}}`, `{{LATIN_MAIN}}`, `{{LATIN_SANS}}` with rows for macOS, Windows and Linux. The Windows row is a reasonable default, not compile-tested.
- `compile.sh` converted to LF line endings.

## Original

- `scripts/check_trace.py` (number / equation / figure trace check, with tests and fixtures) and the matching step 5 in SKILL.md. Identical copies are in `defense-pptx` and `academic-poster`.
- Routing and the "When NOT to use" split against `academic-defense-beamer` and `defense-pptx`.

## Omitted

Repository files (CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, CHANGELOG, issue templates), the precompiled `examples/transformer/defense.pdf` was kept; nothing else dropped.

## Not tested

No TeX installation was available: the theme, the layout skeletons, `compile.sh` and the example were never compiled by us. `extract_figures.py` and `check_trace.py` were tested on small fixtures (tex, docx, pdf inputs).

## Chain integration (2026-11)

- Description trigger 答辩PPT -> Beamer 答辩稿, so 答辩PPT stays with defense-pptx and the router.


## Merged skill: academic-defense-beamer

Merged into `beamer-talk` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `academic-defense-beamer`.

## Provenance: academic-defense-beamer

### Sources
| Project | Path |
|---|---|
| academic-writing-skills (bahayonghang) | `academic-writing-skills/academic-defense-beamer/` and its tests in `tests/skills/academic_defense_beamer/` |

### Taken
The whole skill directory: SKILL.md, scripts (extract, plan, build, check, preview, Typst backend), references, templates/themes, examples, evals and the mini-thesis fixture. Scripts are byte-identical to the source except two comment/message strings.

### Adapted
- Frontmatter: `description` rewritten (English + Chinese triggers), `metadata.stage: defense` added, `allowed-tools` changed to `Bash(python *)`.
- `uv run python` -> `python`; `uv pip install pymupdf` -> `pip install pymupdf` (also in `render_preview.py` and the test that pins that message).
- Pointers: `typst-paper` removed (Typst stays as this skill's own optional backend), `paper-audit` -> `thesis-reviewer`.
- `requirements.txt` added (Jinja2, Pillow, PyYAML required; PyMuPDF optional).
- Tests copied to `tests/` with a path shim. All 250 run; Typst compile tests stay opt-in (`DEFENSE_TYPST_COMPILE=1`).

### Not included
The source bundle's docs/, archive/, CI and the sibling skills.

### Chain integration (2026-11)

- Description trigger 答辩PPT/预答辩 -> 答辩 Beamer / 预答辩 (same reason).
