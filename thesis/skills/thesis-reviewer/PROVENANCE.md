# Provenance: thesis-reviewer

## Sources

| Project | Path |
|---|---|
| vibe-thesis-skills (2_学位论文写作/vibe-thesis-skills) | `skills/thesis-reviewer/` (SKILL.md, references/review-checklist.md); `skills/academic-writing/references/humanizer-zh-patterns.md`; repo README section 设计边界与学术诚信 |

## Taken unchanged

Part A (macro review A1-A5), Part B (three-round semantic review, REP/RED/CON/TRM/LNK/FMT), Part C (AI-style review dimensions and AIT/AIS/AIV/AIF/AIW/AIP tags), output formats, `references/review-checklist.md`.

## Adapted

- Frontmatter: new description with Chinese triggers and exclusions, `metadata.stage: review`.
- Added a sibling-routing table (`latex-thesis-zh`, `review-simulator`, `integrity-audit`, `stats-audit`, `thesis-polish-zh`, `chapter-structure-refactor`), a 目录约定 section and an 学术诚信与正当使用 section (the latter adapted from the source repo README, which the original linked to).
- `humanizer-zh-patterns.md` is a copy of the canonical file in `thesis-polish-zh/references/` so the skill stays self-contained (links to `../academic-writing/...` replaced).
- Part C now states it is not a plagiarism judgement and not a detector-score estimate; the optional scripts are self-check aids.
- Mentions of the source skill `academic-writing` renamed to `thesis-polish-zh`.
- Added a table of contents to the copied reference.

## Original

Routing table, 目录约定, integrity wording, description.

## Left out

Source per-skill README.md and LICENSE files; `agents.md` project control panel (not a skill).

## Chain integration (2026-11)

- Added Overview and When to use, a row and precedence note against latex-thesis-zh, and an A3 bullet that reconciles thesis claims against a claim ledger from result-to-claim when one exists.
