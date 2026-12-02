# Provenance: research-explore

## Sources

RigorPilot-Skills: `skills/ai-research-explore` (SKILL.md, `scripts/orchestrate_explore.py`, `write_outputs.py`, `passes/`, `lookup/`, `references/`), `skills/explore-code` and `skills/explore-run` (planner scripts and policies), the helper scripts they call (`repo-intake-and-plan/scan_repo.py`, `env-and-assets-bootstrap/plan_setup.py`, `analyze-project/analyze_project.py`, `minimal-run-and-audit/run_command.py`, `run-train/run_training.py`), `shared/scripts/` runtime, and shared references (explore-variant-spec, research-thinking-loop, research-rigor-principles, deep-learning-experiment-principles, research-pitfall-checklist, agent-operating-principles).

## Taken

All of the above, unchanged except as listed.

## Adapted

- SKILL.md rewritten as one entry for the three exploration skills, with the authorization gate first and routing to sibling skills.
- `orchestrate_explore.py`: shared and helper lookup now resolve inside the skill (`scripts/shared/scripts`, `scripts/_skills/<name>/scripts`); a path guard makes sibling modules importable under `python -I`.
- `write_outputs.py`: writer lookup points at `scripts/shared/scripts/write_explore_bundle.py`.
- `explore-code`/`explore-run` policies renamed `references/explore-code-policy.md` and `explore-run-policy.md`.
- `tests/`: 14 of 19 RigorPilot explore and lookup tests, paths rewritten; fixtures moved to the system temp dir.

## Omitted

The standalone `explore-code`/`explore-run` skills as separate entries; lookup provider tests, GitHub/DOI/arXiv provider tests (network), the legacy-contract tests; `agents/openai.yaml` of the sources.

## Not tested

Execution of variants (`--run-selected-variants`) on real code, real training, network lookup providers, Zotero lookup. Planning and output-writing were tested on small fixture repositories.


## ResearchBox workflow updates

The original campaign controller borrows the bounded iteration and handoff concepts from the local Research Harness autoresearch-loop and daily-brief skills. Its implementation uses ResearchBox runtime, experiment and queue components.
