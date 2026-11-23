# Authoring contract (router)

Same shape as the sibling projects `paper`, `thesis`, `research` and
`presentation`; the structure and lint rules are those of `research`, whose scripts
are copied here. The body may be Chinese. Checks: `python scripts/lint_skills.py`, `python scripts/lint_project.py`,
`python scripts/build_meta.py --check`, or `python scripts/lint_all.py` from the repository root.

This project holds one skill, `research-router`. It carries no stage logic; each chain has its own router.

## Fidelity rules

Canonical rules for the whole collection: `contracts/FIDELITY.md`. This skill adds none of its own.

## Keeping it thin

- A routing table row names exactly one entry skill. If a row needs a paragraph of conditions, the condition belongs
  in that chain's own pipeline, not here.
- The hand-off summary in `SKILL.md` must agree with `contracts/CLAIM_LEDGER.md` and `PAPER_CONTRACT.md`. When a
  contract changes, update the summary in the same commit.
