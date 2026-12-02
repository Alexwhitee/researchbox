# Provenance: paper-pipeline

## Sources

| Project | Path | License |
|---|---|---|
| Supervisor-Skills (HKUSTDial, anchor project) | stage order taken from the repository README and handbook chapters 1 to 6 | CC BY-NC-SA 4.0 |

## What was taken

The lifecycle order (idea, literature, plan, write, figures, polish, review,
rebuttal). Only the ordering idea.

## What is original

All text. The stage-gate concept was informed by reading the staged
orchestration idea in `academic-research-skills/academic-pipeline` (CC BY-NC
4.0); no text, structure, or stage names were copied, and that project's
10-stage design was deliberately not reproduced.

## Extension (checkpoints, review loop, mid-entry)

Sources read: `academic-research-skills/academic-pipeline` (SKILL.md Mid-Entry and
Revision Loop sections; references `two_stage_review_protocol.md`, `mode_advisor.md`,
`integrity_review_protocol.md`, `score_trajectory_protocol.md`,
`passport_as_reset_boundary.md`, `pipeline_state_machine.md`;
`templates/pipeline_status_template.md`, `references/progress_dashboard_template.md`).

- Taken as ideas, restated in plain text: integrity checks bracketing the review loop;
  a two-stage review (first review, then verification review against the first round's
  items); the rule that mid-entry cannot skip the integrity check and that an old report
  never replaces a new one; the misrouting table; the three-round correction limit with a
  recorded author decision; starting a fresh session at a stage boundary.
- Adapted: the dashboard became a plain-markdown status file
  (`assets/PIPELINE.template.md`); stage names were mapped to this repository's skills.
- Original: all wording, the checkpoint table, the pass rule.
- Left out: the 10-stage state machine and its transitions, material passport and its
  hash ledger, reset-boundary protocol and resume command, orchestrator, state-tracker and
  collaboration-depth agents, plagiarism and tortured-phrase advisories, adapters,
  compliance checkpoint agents, and all runtime flags.

## Not included

No state machine, no artifact schemas, no automatic stage advancement: the
author confirms every gate.

## Chain integration (2026-11)

- Added an Experiments stage (routes to experiment-pipeline), a claim-ledger gate on result claims, and three Boundaries bullets: results prose never exceeds the ledger; idea-evaluator verdicts and simulated scores are diagnostics; vibe-research-workflow is a behaviour guide and exemplar-learning is optional. stage-gates.md and checkpoints-and-loop.md carry the matching gate text.
- Figures row builds with presentation-pipeline; added a Talk and poster stage; external_skills.txt gained presentation-pipeline.
- When NOT to use: research-router picks the chain when the request is about experiments, a thesis, or figures.


## ResearchBox workflow updates

The counterexample and feedback prompts are original guidance informed by the local Research Harness top-venue-pipeline.

## General CS research workflows

The submission target discovery mode and local shortlist checker use original text and code. Evidence-led candidate triage and source status were informed by the local sci-select, journal-recommender and ChineseResearchLaTeX paper-select-journal workflows. No indexes, sources or scripts were imported.
