# Provenance: research-idea

## Sources

| Project | Path | Use |
|---|---|---|
| ChineseResearchLaTeX-子集 | `skills/research-idea/` (SKILL.md, references, scripts, config) | adapted |

## Taken (adapted)

- `references/research-synthesis.md`, `novelty-check.md`, `report-template.md`: kept the method (research map, O/R anchors, value vs credibility vs near-term effort, two-layer novelty comparison, report contract v3 with three outcomes); rewrote the tool-specific passages to point at `literature-search`, `paper-deep-reader`, `experiment-plan`.
- `references/review-rounds.md`: from `agent-review-prompt.md`; the three-round design kept, `parallel-vibe` replaced by a graded independence rule (fresh-context sub-agent, same-session separation, or user/peer) that must be disclosed.
- `references/merit-audit.md`: condensed from `verifiers/hypothesis-merit/VERIFIER.md` (the seven questions and pass conditions), minus the verifier protocol.
- `scripts/check_idea_report.py`: new stdlib checker for the report structure, replacing `validate_report.py` and `check_completion.py`.

## Original

SKILL.md, `assets/example-report-recommended.md` (synthetic), the 12 tests.

## Left out

The whole BSK runtime: `start_workflow.py`, `phase_entry.py`, `edge_rules.py`, `init_workspace.py`, `check_dependencies.py`, `check_completion.py`, five State files, two Verifier files and the stage-readiness evidence-consistency script, `config.yaml` runtime graph, completion-evidence schema, receipts and hashes, `.bensz-api` task workspace, `bensz-collect-bugs` and BAC conventions, dependencies `research-topic-extractor`, `research-literature-radar`, `research-literature-interpretation`, `parallel-vibe`. Reason: they need the BSK kernel and sibling skills that are not part of this project; the domain method was kept and the machinery dropped.

## Tested

`python -I tests/test_check_idea_report.py`: 12 tests pass (example passes; missing frontmatter, missing section, missing field, no falsifiability wording, dangling citation, References not last, self-review claiming eligibility, leaked internal path, outcome/section mismatch, exit codes). Not tested: an actual end-to-end idea investigation with `literature-search` and `paper-deep-reader`.


## Merged skill: idea-evaluator

Merged into `research-idea` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `idea-evaluator`.

## Provenance: idea-evaluator

### Sources

| Project | Path | License |
|---|---|---|
| Supervisor-Skills (HKUSTDial, anchor project of this repository) | `skills/idea-evaluator/` | CC-BY-4.0 as declared in frontmatter; project license CC BY-NC-SA 4.0 |

### What was taken

The whole skill directory, unchanged in content: SKILL.md body and every file under `references/`.

### Local changes

- Frontmatter: added `metadata.stage` for the project index.
- Removed the phrase "(separate plugin)" after sibling skill names, because all skills now live in one repository.

### Not included

Nothing omitted.


## ResearchBox workflow updates

The optional probe workflow was informed by the local Research Harness research-idea-loop. It uses original text and the existing ResearchBox planning and evidence conventions.

## Evidence-backed proposal revisions

Design reference: local auto-idea at 8e4b8d2 (research positioning, claim comparisons, bounded revision and topic selection, research preferences). No repository-level license was found. The workflow text, local Python checks and synthetic fixtures were independently written for ResearchBox. No upstream code, prompt, API client, model configuration or GEPA dependency was imported. The original structural checker remains usable on standalone v3 reports.

The former quick evaluator's Strong Accept action now prioritizes investigation. It cannot approve a handoff. The repository's contracts tests exercise a synthetic, offline handoff using the actual search pool, paper-card preparation, report and experiment-card checks. Live retrieval quality remains outside those tests.
