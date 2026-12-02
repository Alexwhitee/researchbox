# Provenance: experiment-plan

## Sources (all read-only, under `3_科研过程/`)

| Project | Path |
|---|---|
| Auto-claude-code-research-in-sleep subset | `skills/experiment-plan/SKILL.md`, `skills/ablation-planner/SKILL.md` |
| labrat subset | `skills/experiment-design/SKILL.md` |
| build-research-evidence | `.agents/skills/experiment-orchestrator/SKILL.md`, `docs/PROTOCOLS.md`, `templates/experiment_card.yaml`, `schemas/experiment_card.schema.json`, `templates/experiment_contract.yaml` |

## Taken (restated, not copied verbatim)

- From `experiment-plan`: the claim-driven storyline (primary and supporting claim, anti-claim,
  minimum convincing evidence), the five default experiment blocks, main/appendix/cut placement, the
  five milestones with stop/go gates, the plan and tracker document structures, the rules
  "every experiment defends a claim" and "prefer strong baselines over long lists".
- From `ablation-planner`: reviewer-perspective ablation design, the per-ablation fields, priority
  1 to 5, feasibility cut with re-prioritization, no no-op ablations, record negative results.
- From `experiment-design`: single-variable isolation, matrix choice (full factorial, sequential
  elimination, Latin square), resource estimate, config stubs, analysis plan before running,
  verification checklist.
- From `experiment-orchestrator` and its templates: the experiment card as the unit (hypothesis,
  changed and controlled variables, expected and falsifying results, confounders, dependencies,
  budget), the completion contract (acceptance, rejection, stop once decided, extensions need a
  named evidence gap), the card lifecycle, approval before execution, P0 gate, cheap results never
  become formal evidence, never refine without a diagnosis, stop and tell the author when a primary
  claim is contradicted.

## Adapted

- The card schema of build-research-evidence (about 30 required fields tied to its state
  machine) was reduced to the fields a human-driven plan needs, plus an `unlock_condition` for
  ablation cards, and expressed as a JSON file checked by `scripts/validate_cards.py`.
- The ablation planner's mandatory Codex MCP design step became an optional second-reviewer pass
  with a disclosed self-review fallback.
- `refine-logs/` output directory became `experiment-plan/`.

## Original

`scripts/validate_cards.py`, `tests/test_validate_cards.py` (21 tests), the example and template
card files, the unlock rule (an ablation cannot start before its P0 dependency is completed), the
budget-sum check, and the SKILL.md wording.

## Omitted

The research state machine, Human Gates, state/registry/budget tracker tools, Method Realization
search (candidate mechanisms, cheap protocols, design envelopes), the context-view tooling, and
the evidence-freeze and report builders of build-research-evidence; the output versioning,
manifest and language protocols and the `/research-refine` composition chain of the ARIS subset.

## Chain integration (2026-11)

- Start from the paper contract's Claims table when one exists and keep its ids C1.. (one added paragraph in Core procedure step 1).


## ResearchBox workflow updates

The protocol amendment checklist was informed by the local Research Harness autoresearch-loop. The checklist uses the existing ResearchBox card lifecycle.

## General CS research workflows

The optional general CS evaluation protocol uses original guidance built on the existing experiment card. AERS supplied the idea of pairing numeric acceptance with behavior checks.
