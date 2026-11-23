# Provenance: thesis-pipeline

## Sources

Original text. The stage order follows the skills present in this project and the thesis
workflow described in the migrated skills' own SKILL.md files (latex-thesis-zh,
academic-defense-beamer, thesis-reviewer). Structure mirrors `paper-pipeline` from the
sibling project.

## Taken / adapted

The router pattern (detect stage, one primary skill, entry gate, one-line log) from
`paper-pipeline`.

## Not included

The 10-step generative workflow of `thesis-creator` (topic to full draft, AIGC-rate
reduction, Word export): moved to `buyong` because it generates the thesis for the author and
tunes text against detectors, which conflicts with this project's fidelity rules.

## Chain integration (2026-11)

- Rewritten as a self-owned chain: stage table now starts at topic and design (research-idea), adds experiments and evidence (experiment-pipeline) and claim reconciliation (thesis-reviewer), and no longer routes through paper-pipeline. Language-agnostic paper-chain tools stay as named optional tools. stage-gates.md matches.
- When NOT to use: research-router picks the chain when unsure.
