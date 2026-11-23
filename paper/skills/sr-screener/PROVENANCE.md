# Provenance: sr-screener

## Sources

| Project | Path | Used for |
|---|---|---|
| academic-research-skills (Cheng-I Wu; `sr-screener` contributed by erfanz97) | `sr-screener/` | everything below |

## Taken (logic unchanged)

- `scripts/srlib.py`, `prepare_records.py`, `prepare_fulltext.py`, `merge_decisions.py`,
  `build_outputs.py` from `sr-screener/scripts/`. Standard library only, UTF-8, relative paths.
- `assets/templates/prompts.md` (the only reviewer wording) and `screening_config.template.json`.
- `assets/examples/` (illustrative diagnostic-accuracy protocol, its config, a quick-mode example).
- Decision rules, quality control, agreement statistics, PRISMA mapping, failure cases:
  condensed into `references/` from the source's decision_rules, quality_control,
  reporting_and_handoff, failure_paths, reviewer_roles, protocol_template.

## Adapted

- `scripts/build_workflow.py` became `scripts/build_prompts.py`. The source generated JavaScript for
  a bespoke Workflow runtime; this version always writes one prompt file per reviewer call plus
  `index.json` (the path the source offered as `--emit-prompts`), and keeps the pilot gate, cost
  estimate, review-identity registration, and amendment handling. The `--return-decisions` option
  and the runtime scope check in the generated script were dropped; `merge_decisions.py` still
  rejects IDs outside a reviewer's batch and results bound to another review revision.
- `assets/agents/screening-reviewer-agent.md`: the source's reviewer subagent, with plugin-install
  notes and references to the source suite's shared files removed.
- `srlib.py`: plugin-prefixed reviewer-name aliasing removed; `agent_type` is used as written.
- `build_outputs.py`: methods text and corpus header no longer name the source suite or its
  passport format; the corpus is a plain `literature_corpus[]` YAML list.
- Protocol Architect, QC Auditor, and Reporter agent files were folded into `references/protocol-design.md`,
  `references/quality-control.md`, and `references/outputs-and-handoff.md`.

## Original

`SKILL.md` wording, `references/orchestration.md` (prompt-file path, resume, mode recipes), routing
to this repository's sibling skills.

## Left out

- `templates/workflows/*.js` and the Workflow-runtime orchestration.
- The source's routing core, mode-registry entry, model-tiering and plugin-install material, and its
  Persian trigger keywords.
- Material Passport and schema coupling for the corpus file.
- Data extraction, risk of bias, meta-analysis: not in the source either.

## Tested

Pipeline run end to end on a synthetic 10-record RIS (one duplicate, one seed): prepare, pilot
prompts, merge with a conflict, pilot-gate refusal, pilot comparison against team labels,
adjudication, required QC recheck, override, outputs (CSV log, RIS groups, PRISMA, methods, corpus),
and full-text PDF matching. Reviewer replies were simulated by hand; no model was called.
