# Provenance: thesis-polish-zh

## Sources

| Project | Path |
|---|---|
| vibe-thesis-skills (2_学位论文写作/vibe-thesis-skills) | `skills/academic-writing/` (SKILL.md, references/, scripts/ai_detector.py, text_analyzer.py, requirements.txt); repo README section 设计边界与学术诚信 |

## Taken unchanged

Both modes (格式化/润色 and 人味化), all nine references, workflow and self-check list, the two scripts' logic.

## Adapted

- Renamed `academic-writing` to `thesis-polish-zh` (frontmatter, SKILL.md, references, script banners).
- Frontmatter: new description, `metadata.stage: write`.
- Added 目录约定 (draft directory `my-thesis/`, source files not edited), an 学术诚信与正当使用 section adapted from the source README, a sibling table pointing to `revision-gate` and `paper-polish` for English/LaTeX text.
- `ai_detector.py` report gained one line stating it is a self-check aid, not a detector score. No other script change; run under `python -I`, UTF-8, no absolute paths. `jieba` is optional (`requirements.txt`).
- Chapter examples about one specific engineering thesis marked as examples to adapt.
- Added a table of contents to the long references; `humanizer-zh-patterns.md` marked canonical (copy lives in `thesis-reviewer/references/`).

## Original

Sibling table, 目录约定, integrity wording, description.

## Left out

Source per-skill README.md and LICENSE.

## Chain integration (2026-11)

- Added Overview and When to use. Boundary against latex-thesis-zh drawn by input form (Markdown or pasted text here, .tex project there), rule precedence stated (latex-thesis-zh deai wins), and the semicolon advice in rewriting-examples.md example 1 reworded to match deai/guide.md.


## Merged skill: formula-normalizer

Merged into `thesis-polish-zh` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `formula-normalizer`.

## Provenance: formula-normalizer

### Sources

| Project | Path |
|---|---|
| vibe-thesis-skills | `skills/formula-normalizer/` (SKILL.md, references/formula-rules.md, algorithm-template.md, symbol-consistency.md) |

### Taken

Workflow, normalization rules, symbol-consistency method, the algorithm-comparison template and all three reference files; no logic changed.

### Changed

- Frontmatter: description rewritten (English with Chinese triggers, routing to `latex-thesis-zh`), `metadata.stage: figure`; dropped version/license/topics keys.
- Added a short 目录约定、分工与诚信 section: output goes to a draft directory by default (source default `my-thesis/`), originals are not overwritten, methods and convergence claims in generated comparisons must come from the author or verifiable literature.
- Added a 目录 (table of contents) at the top of the three long reference files.

### Omitted

The skill README and LICENSE copy. Nothing from the skill body was removed.


## Merged skill: image-description

Merged into `thesis-polish-zh` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `image-description`.

## Provenance: image-description

### Sources

| Project | Path |
|---|---|
| vibe-thesis-skills | `skills/image-description/SKILL.md` and the repo README section 设计边界与学术诚信 |

### Taken

Workflow, image-type integration patterns, academic language standards, usage steps, examples and notes, unchanged.

### Changed

- Frontmatter: description rewritten (English with Chinese triggers, routing to `figure-designer` and `svg-flowchart`), `metadata.stage: figure`.
- Added 分工与学术诚信: text-only scope, descriptions grounded in the figure and data the author supplies, nothing invented.
- Replaced the source's "pure text skill, no resources" note's repo context; content kept.

### Omitted

The skill README and LICENSE copy.

### Chain integration (2026-11)

- Added a When to use section.


## ResearchBox workflow updates

The examples and scope guidance use original wording informed by the local anti-defensive-writing (Kiterlin, MIT) and Research Harness sentence-mimic skills.
