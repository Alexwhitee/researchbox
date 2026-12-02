# Provenance: research-router

## Sources

None copied. The routing pattern (detect the stage, name one skill, check the entry gate, keep a one-line log) follows the four existing pipeline skills: `paper-pipeline`, `thesis-pipeline`, `experiment-pipeline`, `presentation-pipeline`.

## Original

The whole skill: the four-block split, the chain table, the two entry checks, and the summary of the hand-off contracts. The contract text it summarises lives in `contracts/` (`PAPER_CONTRACT.md`, `CLAIM_LEDGER.md`, `FIDELITY.md`) and is not shipped with the skill, so the summary in `SKILL.md` is deliberately short.

## Not included

Any stage logic. Each chain keeps its own router.


## ResearchBox workflow updates

The project continuation and handoff route connects to experiment-pipeline. The workflow is implemented in the research package.
