# Provenance: setting-up-reproducible-analysis

## Sources

| Project | Path | Used for |
|---|---|---|
| science-superpowers (subset) | `skills/setting-up-reproducible-analysis/SKILL.md` | the whole discipline: iron law, steps 0 to 5 (detect isolation, isolated workspace, pin environment, fix seeds, raw data immutability and provenance, clean baseline), quick reference, red flags |

## What was taken

The substance of the source skill, kept close to it: the iron law, the procedure, the tables and the red flags.

## What was adapted

Frontmatter, `metadata.stage`, a `When NOT to use` section (repository reproduction goes to `paper-reproduction`), an Output/boundaries section that forbids global installs and worktree creation without the author's go-ahead. The source's R/conda/pip detection snippets were condensed into prose.

## What is original

`scripts/repro_setup.py` (checksum write and verify, environment record, seed snippet) and `tests/test_repro_setup.py`.

## Left out

The source's Related Skills section.

## Tested

`tests/test_repro_setup.py` (4 tests) under `python -I`. The worktree steps were not run.
