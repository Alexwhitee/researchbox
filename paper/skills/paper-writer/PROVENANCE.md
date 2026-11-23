# Provenance: paper-writer

## Sources

| Project | Path | License |
|---|---|---|
| Supervisor-Skills (HKUSTDial, anchor project of this repository) | `skills/paper-writer/` | CC-BY-NC-SA-4.0 as declared in frontmatter; project license CC BY-NC-SA 4.0 |

## What was taken

The whole skill directory, unchanged in content: SKILL.md body and every file under `references/`.

## Local changes

- Frontmatter: added `metadata.stage` for the project index.
- Removed the phrase "(separate plugin)" after sibling skill names, because all skills now live in one repository.

## Not included

Nothing omitted.


## Merged skill: intro-drafter

Merged into `paper-writer` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `intro-drafter`.

## Provenance: intro-drafter

### Sources

| Project | Path | License |
|---|---|---|
| Supervisor-Skills (HKUSTDial, anchor project of this repository) | `skills/intro-drafter/` | CC-BY-NC-SA-4.0 as declared in frontmatter; project license CC BY-NC-SA 4.0 |

### What was taken

The whole skill directory, unchanged in content: SKILL.md body and every file under `references/`.

### Local changes

- Frontmatter: added `metadata.stage` for the project index.
- Removed the phrase "(separate plugin)" after sibling skill names, because all skills now live in one repository.

### Not included

Nothing omitted.


## Merged skill: section-playbook

Merged into `paper-writer` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `section-playbook`.

## Provenance: section-playbook

### Sources

| Project | Paths used | License |
|---|---|---|
| paper-writing-skill (Arpit Gupta, SNL lab) | `section_rhetorical_moves/related_work.md`, `design.md`, `evaluation.md`; `writing_checklists/related_work_questions.md`, `design_questions.md`, `evaluation_questions.md`; `story_mode.md`; `story_document.md` and `brainstorming_guide.md` (ideas only); `author_profile/gate_mechanical.md` | MIT (Copyright (c) 2026 Arpit Gupta) |
| Great-AAAI-Writing-Skills (HansonLegacy) | `sections/title.md`, `abstract.md`, `method.md`, `experiments.md`, `related-work.md`, `conclusion.md`; `modules/sentence-craft.md`, `caption-writing.md`, `distilled-patterns.md` | MIT (Copyright (c) 2026 HansonLegacy) |

Also read, to extend rather than duplicate: this project's
`paper-writer/references/section-guidance.md`, `paper-writer/references/section-conventions.md`,
and `intro-drafter/SKILL.md`.

### What was taken

Nothing verbatim. All content is condensed and rewritten in English; the Great-AAAI
sources are Chinese and were translated and restructured.

### What was adapted

- `references/related-work.md`, `method.md`, `experiments.md`: the move sequences
  and question checklists from paper-writing-skill, with its systems-venue and
  lab-specific material (SNL macros, internal tool references, lab voice) removed
  and the generic rules generalized; paper-type structures and tables from the
  AAAI section guides.
- `references/story-to-outline.md`: the ten-step story mode from paper-writing-skill,
  shortened, with its tool, repository, and subagent mechanics removed.
- `references/title.md`, `abstract.md`, `conclusion.md`: from the AAAI section guides.
  Statistics from the 50-paper sample are reported as descriptive of that sample.
- `references/captions.md`, `sentence-craft.md`: from the AAAI caption and
  sentence-craft modules. The mechanical self-audit is the non-duplicative part of
  paper-writing-skill's mechanical gate (the AI-tone vocabulary lists already live in
  `paper-polish`).

### Marking of venue-specific rules

Every rule that comes from the AAAI sources and depends on the AAAI author kit or
the sample of AAAI award papers (page budgets, word counts, type sizes, caption
placement, anonymity details) is marked **[AAAI-derived]** in the reference files
and described as a default to verify against the current call for papers.

### Original to this skill

The routing, the procedure in `SKILL.md`, the "questions the section must answer"
lists, the combined self-checks, and the cross-references to sibling skills.

### Deliberately left out

- Lab-specific voice rules, a blanket ban on passive voice, and house LaTeX macros.
- The Introduction guides (covered by `intro-drafter`).
- AAAI review-simulator, scoring, format-compliance, and double-blind modules
  (belong to `review-simulator` and `venue-compliance`).
- The AAAI paper-corpus data and award-paper case studies.
- paper-writing-skill's pipeline stages, loop mode, red-team protocol, and
  figure-generation guides.

### Licensing note

Distributed under the project license (CC BY-NC-SA 4.0). Both source projects are
MIT; their copyright notices are retained here.

## nature-skills integration

- Adapted [nature-summary-paragraph.md](https://github.com/Yuan1z0825/nature-skills/blob/14ca69710cae192325395a380e9cdd4ae5d9d0c8/skills/nature-writing/references/nature-summary-paragraph.md) under the upstream Apache-2.0 license.
