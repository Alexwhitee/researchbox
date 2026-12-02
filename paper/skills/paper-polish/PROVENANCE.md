# Provenance: paper-polish

## Sources

| Project | Path | License |
|---|---|---|
| Supervisor-Skills (HKUSTDial, anchor project of this repository) | `skills/paper-polish/` | CC-BY-NC-SA-4.0 as declared in frontmatter; project license CC BY-NC-SA 4.0 |

## What was taken

The whole skill directory, unchanged in content: SKILL.md body and every file under `references/`.

## Local changes

- Frontmatter: added `metadata.stage` for the project index.
- Removed the phrase "(separate plugin)" after sibling skill names, because all skills now live in one repository.

## Not included

Nothing omitted.


## Merged skill: revision-gate

Merged into `paper-polish` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `revision-gate`.

## Provenance: revision-gate

### Sources

| Project | Paths used | License |
|---|---|---|
| academic-deai (Academic DeAI contributors) | `scripts/content_lock.py`, `scripts/text_io.py` (logic only), `references/revision-rubric.md`, `references/voice-and-context.md`, `references/integrity-and-disclosure.md` (stance only), `assets/revision-report-template.md` (structure only), `SKILL.md` (decision rules) | MIT (Copyright (c) 2026 Academic DeAI contributors) |
| academic-revision-checklist (Nanjie (Jimmy) Rao) | `SKILL.md`, `references/checklist.md`, `references/patterns.md`, `references/reading-protocols.md`, `references/workflow.md`, `scripts/flag_candidates.py` | text: CC BY 4.0; scripts: MIT (Copyright (c) 2026 Nanjie (Jimmy) Rao) |

Attribution for the CC BY 4.0 text: the 66 rules, the 16-item quick list, the
reading protocols, and the workflow are adapted from academic-revision-checklist
by Nanjie (Jimmy) Rao (https://creativecommons.org/licenses/by/4.0/). They were
translated and condensed into English, grouped under the original rule codes
P1 to P66, and the examples quoted in `references/rules-checklist.md` are from
that project.

### What was taken verbatim or near-verbatim

- `scripts/flag_candidates.py`: the whole script, with one change (UTF-8
  console output). It keeps its MIT header.
- The rule codes P1 to P66 and the one-line rules, in English.
- The prompt for a reader with no background and the report-item structure.

### What was adapted

- `scripts/content_lock.py`: rewritten as one English-only, standard-library file
  from academic-deai's `content_lock.py`. The number, citation, DOI/URL, and
  protected-span extraction logic is adapted. New: LaTeX reference and label
  keys, plain "Figure N" mentions, named entities, hedge and booster strength,
  quantifiers and number words, LaTeX layout masking, a FAIL / REVIEW / PASS
  status, and DOCX reading by `zipfile`. Chinese-language markers, PDF
  extraction, and the Chinese UI were removed. Keeps an MIT header.
- `references/detemplating-and-voice.md`: academic-deai's revision rubric and
  voice guidance, translated and condensed; the Chinese-specific material was
  dropped.
- `references/content-lock.md`, `references/revision-record-template.md`:
  original text describing the adapted script and report.

### Original to this skill

The procedure in `SKILL.md`, the split between hard locks and soft signals, the
rules for reading each category, the semantic review questions, and the
routing to sibling skills.

### Deliberately left out

- academic-deai's `style_audit.py`, `style_metrics.py`, `style_patterns.py`,
  `rhetorical_texture.py`, `revision_gate.py`, `revision_guard.py`: overlap with
  `paper-polish` guardrails, depend on length constraints, or are tuned to
  Chinese review articles.
- academic-deai's bilingual, translation, and Chinese journal guides: the project
  is English-only.
- academic-revision-checklist's `lessons.md` and the long example commentary in
  `patterns.md`: dissertation-specific narrative.

### Licensing note

This skill is distributed under the project license (CC BY-NC-SA 4.0) as a
whole. The two scripts keep their MIT headers and their original copyright
notices.

## nature-skills integration

- Adapted [published-article-patterns.md](https://github.com/Yuan1z0825/nature-skills/blob/14ca69710cae192325395a380e9cdd4ae5d9d0c8/skills/nature-polishing/references/published-article-patterns.md) under the upstream Apache-2.0 license.


## ResearchBox workflow updates

The scope, tradeoff and exemplar guidance uses original examples and wording informed by the local anti-defensive-writing (Kiterlin, MIT) and Research Harness sentence-mimic skills.

## General CS research workflows

The optional reverse outline adapts the idea of paragraph-to-argument mapping from the local Research-Paper-Writing-Skills, in original wording governed by ResearchBox's content lock.
