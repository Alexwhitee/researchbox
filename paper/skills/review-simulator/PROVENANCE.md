# Provenance: review-simulator

## Sources

| Project | Files read | License (from its LICENSE file) |
|---|---|---|
| paperjury (Yiran Wang) | `SKILL.md`, `references/review-engine-v3.md`, `reviewer-personas.md`, `ledger-schema.md`, `methodology.md` | MIT |
| nature-skills subset (nature-reviewer) | `SKILL.md`, `references/review-axes.md`, `report-structure.md`, `role-boundaries.md`, `technical-concern-taxonomy.md`, `qa-checklist.md`, `forensic-consistency-audit.md` | Apache-2.0 |
| Great-AAAI-Writing-Skills (HansonLegacy) | `modules/review-simulator/` (`scoring-rubric.md`, `scoring-calibration.md`, `review-template.md`), `rules/aaai-review-scoring.json` | MIT |
| paper-writing-skill (Arpit Gupta) | `red_team_protocol.md` | MIT |

The project license of this repository is CC BY-NC-SA 4.0. MIT and Apache-2.0
material is adapted with attribution kept here and in reference footers.
Apache-2.0 notice: content derived from nature-skills is modified (condensed,
generalized from a single journal to any venue, restructured); the upstream license
text is in the upstream `LICENSE` and applies to the derived portions.

## Adapted

- `references/panel-and-isolation.md`: blind-reviewer, emphasis-lens, and freeze-then-
  compare rules from nature-reviewer; persona core, two-pass read, anti-skim coverage,
  and venue families from paperjury; fresh-context independence and pasted-evidence
  rule from the paper-writing-skill red-team protocol. Reconciled a conflict: paperjury
  assigns subfield "domain reviewers", nature-reviewer forbids specialist personas.
  This skill allows a subfield focus as a lens on the paper's own content and forbids
  invented biographies.
- `references/concern-ledger.md`: field set, twelve axes, applicability rule, severity
  and blocking calibration, and consensus rule from nature-reviewer; verbatim quote
  verification, one-line summaries, and never-silent drops from paperjury.
- `references/forensic-audit.md`: condensed from nature-reviewer's forensic audit.
- `references/scoring.md` and `scripts/score_calc.py`: scale, anchors, statuses,
  weights, gates, coverage, confidence arithmetic, and the non-probability stance from
  the Great-AAAI review simulator, generalized from AAAI to any venue. The numbers are
  that project's heuristic.
- `references/output-and-handoff.md`: reviewer and synthesis anatomy from
  nature-reviewer; footer rule and rebuttal-priority table from the Great-AAAI
  template.

## Original

- `scripts/score_calc.py`: compact rewrite (about 190 lines) of the upstream scoring
  logic; the upstream script is 749 lines and AAAI-specific, and was not copied.
- `scripts/ledger_check.py`: validator for the concern ledger, including the
  verbatim-anchor check. Rules are drawn from the sources above; the code is new.
- The concern-type mapping to `rebuttal-guidance`, the boundary between this skill
  and `pre-submission-reviewer`, `SKILL.md`, and all sample files in `assets/`.

## Tested

`score_calc.py`: three scorecards (clean, gated, incomplete) plus invalid input; the raw
score for the clean card (3.426) matches a hand calculation, a gate caps Overall at 2.0,
a missing required dimension yields N/A, invalid input exits 2.
`ledger_check.py`: a valid ledger passes with `--manuscript`; a ledger with a fabricated
quote, a blocking minor, an id/severity case mismatch, an unknown axis, a missing
pointer, and a silent drop reports all six violations. Python 3.12, Windows.

## Deliberately left out

- paperjury's courtroom engine (juries, trial, recall audit, clerk loop, auto mode),
  its Node scripts, and its edit-application machinery. They are heavy orchestration
  tied to its own workflow runtime and to automated edits; this skill stays a
  read-and-report skill and never edits the manuscript.
- nature-reviewer's Nature-specific editorial criteria and domain-specific review gates
  (chemistry, climate, and similar). The Nature-style axes are replaced by neutral
  criteria plus the venue's own when known.
- The Great-AAAI AAAI-specific scoring script, corpus statistics, and event wording.
- The v2 panel discussion states (author response, concede and maintain rounds): they
  belong to a later rebuttal-rehearsal step, which `rebuttal-guidance` covers.

## Extension (journal mode, re-review, calibration, templates)

Sources read: `academic-research-skills/academic-paper-reviewer` (SKILL.md; agents
`eic_agent`, `devils_advocate_reviewer_agent`, `editorial_synthesizer_agent`,
`field_analyst_agent`, `methodology_reviewer_agent`; references
`editorial_decision_standards`, `re_review_mode_protocol`, `calibration_mode_protocol`,
`review_criteria_framework`, `review_quality_thinking`, `sprint_contract_protocol`;
templates `peer_review_report`, `editorial_decision`, `author_letter`,
`revision_response`) and `academic-research-skills/academic-pipeline`
(`score_trajectory_protocol.md`).

- Taken as ideas, restated as plain procedures: editor triage and journal-fit card; the
  devil's-advocate challenge list and its critical-finding test; the field-norm rule that
  downgrades ungrounded severity; the four editorial decision categories, reject
  subtypes, split and outlier handling, and the decision principles (symmetric burden,
  criteria not base rates, register is not severity); re-review's three ordered passes,
  item verdicts, goalpost guard, and verdict-to-decision table; calibration's gold-label
  isolation, directional tier, error metrics, and severity-grounding classes; criterion
  trajectory.
- Adapted: the re-review decision table became `scripts/rereview_decision.py`, working on
  this skill's existing ledger (obligation class derived from `severity` and `blocking`);
  the four templates in `assets/templates/` are shortened rewrites of the source
  templates in this skill's ledger terms.
- Original: the mode integration in SKILL.md, the sample verdict files, the script.
- Left out: sprint-contract JSON, phase-boundary and write-scope fences, hash-bound
  manifests and schemas, dissent records and adjudication loops, cross-model transport,
  provenance artifacts, model tiering, guided (Socratic) mode, and the author-letter
  language and linter machinery. The five-seat panel is reduced to the existing
  two-to-four lenses plus an editor and a devil's-advocate seat.
- Existing scripts `ledger_check.py` and `score_calc.py` were not modified; both were
  re-run and pass on their samples.

Tested: `rereview_decision.py` on a valid pair (accept, rule B6), a bad file (7
violations: unknown ledger id, missing verdict, fabricated quote, blocking minor, missing
anchor and reason, incomplete escalation), and every rule B1 to B6, the escalation floor,
and the guard (a `previously_missed` major does not move the decision). Python 3.12,
Windows.

- Nothing was taken from `oral-paper-skill`.

## nature-skills integration

- Adapted [forensic-consistency-audit.md](https://github.com/Yuan1z0825/nature-skills/blob/14ca69710cae192325395a380e9cdd4ae5d9d0c8/skills/nature-reviewer/references/forensic-consistency-audit.md) under the upstream Apache-2.0 license.
