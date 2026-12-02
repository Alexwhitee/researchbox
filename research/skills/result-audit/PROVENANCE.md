# Provenance: result-audit

## Sources

| Project | Path | Used for |
|---|---|---|
| build-research-evidence | `.agents/skills/result-auditor/SKILL.md` (and its `schemas/result_record.schema.json` for field names) | independent first pass on raw evidence, validity and fairness checks, the seven result types, failure levels F1 to F3, diagnosis fields, formal versus preliminary evidence |
| Auto-claude-code-research-in-sleep (subset) | `skills/experiment-audit/SKILL.md`, `skills/shared-references/experiment-integrity.md`, `reviewer-independence.md` | integrity checks A to F, evaluation types and claim ceilings, prohibited patterns, independent-reader rule |
| Auto-claude-code-research-in-sleep (subset) | `skills/analyze-results/SKILL.md` | comparison table, statistical reading, observation / interpretation / implication / next-step findings |

## What was taken

Concepts, the checklist content and the taxonomies, restated in plain procedures.

## What was adapted

- The source auditor depends on a framework (`tools/context_view.py`, `docs/*PROTOCOL*.md`, an experiment registry, schema-valid records). None of that is needed here: the isolation rule and the record fields became a procedure and a markdown report template.
- The source integrity audit prescribes a specific external reviewer service, pinned model names, MCP tool calls, trace-saving and a repository-wide helper resolver. Replaced by `references/second-opinion.md`: any independent reader, with a disclosed self-review fallback.
- The source's pipeline hooks (advisory automatic run, `EXPERIMENT_AUDIT.json` read by other skills) became a plain hand-off to `result-to-claim`.

## What is original

`scripts/audit_scan.py` (claimed-number versus result-file check, metric dead-code scan, self-normalization grep) and its tests; the report template; the routing to this project's sibling skills.

## Left out

The research-wiki, queue and budget machinery of build-research-evidence; the evidence-completion and method-realization protocols (the venue part lives in `venue-evidence-audit`, the claim part in `result-to-claim`); the machine-readable JSON audit file.

## Tested

`tests/test_audit_scan.py` (7 tests) under `python -I`. The audit procedure itself was not run on a real project.

## Chain integration (2026-11)

- Core procedure step 9: states how PASS/WARN/FAIL map to the ledger's integrity_status values.


## Merged skill: verifying-results-before-claiming

Merged into `result-audit` on 2026-11-23 (skill slimming). The text below is the former PROVENANCE.md of `verifying-results-before-claiming`.

## Provenance: verifying-results-before-claiming

### Sources

| Project | Path | Used for |
|---|---|---|
| science-superpowers (subset) | `skills/verifying-results-before-claiming/SKILL.md` | the whole discipline: iron law, gate function, failure table, red flags, rationalization table, key patterns |

### What was taken

The substance of the source skill, kept close to it: the iron law, the procedure, the tables and the red flags.

### What was adapted

Frontmatter, `metadata.stage`, a `When NOT to use` section routed to this project's siblings. The source's reference to a pre-registration audit script (`prereg.sh`, from a skill not in this project) became a plain instruction: check that the plan was fixed before the data were seen and compare the frozen and current versions.

### What is original

Routing lines.

### Left out

The source's Related Skills section (pointers to skills that are not part of this project).

### Tested

Instruction-only skill; nothing to run.

### Chain integration (2026-11)

- Description trigger 结果能复现吗 changed to 重跑结果一致吗, so that the Chinese word for reproducing is reserved for paper-reproduction.

## General CS research workflows

The paired-comparison audit and CPU fixtures are original. Numeric recovery, injected failures and separate behavior tests were inspired by the local Auto-Empirical-Research-Skills benchmark and eval-harness. No upstream code or data was imported.
