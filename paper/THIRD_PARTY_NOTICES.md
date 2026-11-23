# Third-party notices

Licensing has not been reviewed (exploratory project). It incorporates or adapts
material from the projects below. Each skill's `PROVENANCE.md` lists exactly which
files were taken, adapted, or left out.

| Source project | License | Used in |
|---|---|---|
| Supervisor-Skills (HKUSTDial) | CC BY-NC-SA 4.0 (some skills CC BY 4.0) | the 12 anchor skills, `docs/handbook/zh/`, `docs/handbook/en/`, lint scripts |
| drawio-figures (VCG-Bench authors) | MIT | `skills/drawio-figures` (its own `LICENSE` is bundled) |
| Great-AAAI-Writing-Skills (HansonLegacy) | MIT | `venue-compliance`, `review-simulator`, `paper-writer` |
| paperjury (Yiran Wang) | MIT | `venue-compliance`, `review-simulator`, `latex-toolkit` |
| cvpr-paper-playbook (contributors) | MIT | `venue-compliance`, `rebuttal-writer` |
| paper-writing-skill (Arpit Gupta) | MIT | `review-simulator`, `paper-writer` |
| awesome-rebuttal (contributors) | MIT | `rebuttal-writer` |
| latex-arxiv-SKILL (appautomaton) | MIT | `latex-toolkit`, `survey-paper-writer`, `citation-checker` |
| academic-deai (contributors) | MIT | `paper-polish` |
| academic-revision-checklist (Nanjie Rao) | text CC BY 4.0, scripts MIT | `paper-polish` |
| nature-skills subset | Apache-2.0 (modified: condensed, rewritten for CS/AI) | `review-simulator`, `citation-checker`, `stats-audit` |
| humanizer-zh-next, ChineseResearchLaTeX | MIT | principles only, cited as tags in `rebuttal-writer`; no Chinese material included |

## Also incorporated

| Source project | Used in |
|---|---|
| academic-research-skills (`academic-paper`, `academic-paper-reviewer`, `academic-pipeline`, `sr-screener`) | `sr-screener`, `submission-package`, `integrity-audit`, and the journal/re-review extension of `review-simulator`; ideas for `paper-pipeline` |

## Not incorporated

- `deep-research` and the rest of `academic-paper` from academic-research-skills: they
  overlap Supervisor's `deep-research` and `paper-writer`, and their files exceed the size rules.
- The Claude/Gemini bridge skills and `nature-shared`: out of scope.

Scripts adapted from the sources above keep their original headers.
