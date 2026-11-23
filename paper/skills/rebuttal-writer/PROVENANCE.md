# Provenance: rebuttal-writer

## Sources

| Project | Path | License |
|---|---|---|
| awesome-rebuttal | `SKILL.md`, `references/capabilities/` (experiment triage, response writer, AC summary, safety checker, rehearsal, discussion rounds), `references/strategy-library/`, `references/templates/`, `assets/one-page-rebuttal-template/` | MIT (Copyright 2026 awesome-rebuttal contributors) |
| cvpr-paper-playbook | `skills/cvpr-paper-playbook/references/rebuttal.md` | MIT (Copyright 2026 CVPR Paper Playbook contributors) |
| Supervisor-Skills `rebuttal-guidance` (anchor project) | `skills/rebuttal-guidance/` | read for terminology only: concern types and the four-step response structure; project license CC BY-NC-SA 4.0 |
| paper-writing-skill | `SKILL.md`, section "Help me respond to reviewers" | MIT (Copyright 2026 Arpit Gupta); principle only, used as a `[source]` tag in the journal reference |
| humanizer-zh-next | `references/academic-writing.md`, bullet on review responses | MIT (Copyright 2026 humanizer-zh-next contributors); principle only, same use |
| nature-skills subset | `nature-shared/core/consistency-sweep.md`, `nature-writing/references/submission-package.md` | Apache-2.0; principle only (re-sync the letter after changes; first-submission cover letters are a different artifact) |

## What was taken

- `assets/one-page-rebuttal-template/`: the fallback ECCV/CVPR-style template
  copied unchanged from awesome-rebuttal (`rebuttal.tex`, `cvpr.sty`,
  `eccvabbrv.sty`, `main.bib`, `splncs04.bst`). Its own history header credits
  the CVPR and ECCV author kits; the `.sty` files carry their original notices.
  The sample PDF was left out.
- Distilled, not copied: experiment triage classes, response modes and tone
  rules, the AC fact-ledger idea, the rehearsal isolation rule, the
  rehearsal-versus-gate split, the discussion-round loop and etiquette, and the
  safety gates. Wording is rewritten; the 19 capability files and 17 JSON memory
  schemas were reduced to one ledger CSV and six reference files.

## Adapted or original

- Journal point-by-point response letter and revision cover letter: structure
  is mostly general practice; each rule is tagged `[source]` or `[practice]` in
  `references/journal-response-letter.md`. No journal-specific rule is asserted.
- `scripts/check_draft.py`, `assets/ledger-template.csv`, and `assets/example/`
  are original to this project.

## Left out

- Workspace bootstrap, intake JSON memory, snapshot and git versioning modes,
  Overleaf sync, LaTeX environment detection, code-memory building, and
  `render_snapshot.py`: they manage a runtime state folder that this project
  does not use. Compilation help belongs to `latex-toolkit`.
- Historical success-rate data and mindset clusters stay in `rebuttal-guidance`.
- Nothing from academic-research-skills or oral-paper-skill was used.

## Chain integration (2026-11)

- Boundaries: a concern about a research claim is answered at the strength of that claim's ledger verdict.


## Merged skill: rebuttal-guidance

Merged into `rebuttal-writer` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `rebuttal-guidance`.

## Provenance: rebuttal-guidance

### Sources

| Project | Path | License |
|---|---|---|
| Supervisor-Skills (HKUSTDial, anchor project of this repository) | `skills/rebuttal-guidance/` | CC-BY-NC-SA-4.0 as declared in frontmatter; project license CC BY-NC-SA 4.0 |

### What was taken

The whole skill directory, unchanged in content: SKILL.md body and every file under `references/`.

### Local changes

- Frontmatter: added `metadata.stage` for the project index.
- Removed the phrase "(separate plugin)" after sibling skill names, because all skills now live in one repository.

### Not included

Nothing omitted.

## nature-skills integration

- Adapted [package-consistency-audit.md](https://github.com/Yuan1z0825/nature-skills/blob/14ca69710cae192325395a380e9cdd4ae5d9d0c8/skills/nature-response/references/package-consistency-audit.md) under the upstream Apache-2.0 license.
- Ported [scripts/check_package_consistency.py](https://github.com/Yuan1z0825/nature-skills/blob/14ca69710cae192325395a380e9cdd4ae5d9d0c8/skills/nature-response/scripts/check_package_consistency.py) and its paired check.
- Ported [tests/test_package_consistency.py](https://github.com/Yuan1z0825/nature-skills/blob/14ca69710cae192325395a380e9cdd4ae5d9d0c8/skills/nature-response/tests/test_package_consistency.py) and its paired check.
