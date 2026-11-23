# Provenance: venue-compliance

## Sources

| Project | Files read | License (from its LICENSE file) |
|---|---|---|
| Great-AAAI-Writing-Skills (HansonLegacy) | `scripts/aaai27_check.py`, `rules/aaai27-format-rules.json`, `modules/compliance-quick.md`, `modules/review/03-aaai-format-compliance.md`, `04-aaai-double-blind.md`, `05-aaai-reproducibility.md` | MIT |
| paperjury (Yiran Wang) | `references/submission-compliance.md` | MIT |
| cvpr-paper-playbook (contributors) | `skills/cvpr-paper-playbook/references/sources-and-reproducibility.md`, `templates.md` | MIT |

The project license of this repository is CC BY-NC-SA 4.0. MIT-licensed material is
adapted with attribution kept here and in file headers.

## Taken verbatim or near-verbatim

- `scripts/aaai27_check.py`: upstream checker, with a new header docstring and one
  changed line (rule file path now `scripts/aaai27-format-rules.json`). Upstream
  copyright: HansonLegacy, MIT.
- `scripts/aaai27-format-rules.json`: upstream rule book with a `_notice` field added.
  It records, per rule, the Author Kit file and lines it was read from.

## Adapted

- `references/aaai27-profile.md`: condensed and translated from the upstream
  `compliance-quick.md` and `03-aaai-format-compliance.md` (originally Chinese).
- `references/anonymity.md`: scan categories, fix patterns, and the "flag, then judge"
  step from upstream `04-aaai-double-blind.md` and from paperjury's semantic-check
  prompt idea, generalized beyond AAAI.
- `references/checklists-and-declarations.md`: audit procedure, consistency classes,
  and the AAAI-27 checklist structure from upstream `05-aaai-reproducibility.md`;
  availability-statement classes and cross-document consistency from the cvpr playbook.
- `references/layout-and-compile.md`: paperjury section B (compile-driven layout and the
  honesty rule), generalized.
- `references/venue-profile-template.md`: status vocabulary from upstream; the profile
  fields themselves are original.

## Original

- `scripts/anonymity_scan.py`: portable Python scanner replacing the upstream bash
  grep snippet, so it runs on Windows. Categories follow the upstream double-blind
  module.
- `SKILL.md`, the venue-agnostic procedure, and the sample fixtures in `assets/`
  (`sample-anonymous-ok.tex`, `sample-anonymous-bad.tex`, `sample-leaky.tex`). The
  fixtures are not official templates.

## Tested

`aaai27_check.py` ran on both anonymous fixtures (clean fixture: no ERROR, only
NEEDS_POLICY and NOT_CHECKED; bad fixture: 9 ERRORs including forbidden packages,
non-anonymous author block, cite in abstract, `trim`/`clip`, manual
`\bibliographystyle`, late section) and on `--stage camera-ready` (reports the
anonymous block and `submission` option as ERROR). `anonymity_scan.py` found all ten
planted leaks in `sample-leaky.tex` and none in the clean fixture. Python 3.12, Windows.
Not tested against the official AAAI Author Kit or a real submission.

## Deliberately left out

- Upstream Title Case, caption-writing, and section-writing modules: writing quality,
  not compliance (see `paper-writer`, `figure-designer`).
- Upstream `aaai_review_score.py` and the review simulator: moved, generalized, to
  `review-simulator`.
- Any page limit, supplementary-material rule, or LLM-use disclosure rule for any venue:
  none of the sources states a verifiable generic value, so these are profile fields to
  fill from the official call, not defaults.
- CVPR, NeurIPS, ICML, ACL, and journal profiles: no source read here contains their
  rules; the template covers them once the user supplies the official text.
- paperjury's Node scripts (`compliance-check.js`, `compile-guard.js`): not ported;
  the Python scripts here cover the portable part.
