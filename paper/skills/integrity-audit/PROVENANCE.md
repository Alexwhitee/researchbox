# Provenance: integrity-audit

## Sources

| Project | Path | Use |
|---|---|---|
| academic-research-skills | `academic-pipeline/references/claim_verification_protocol.md` | adapted: claim population, cited-version rule, multi-source verdict order, risk-stratified sampling, verdict set |
| academic-research-skills | `academic-pipeline/agents/claim_ref_alignment_audit_agent.md` | adapted: sub-claim decomposition, partial verdict, defect types, uncited-assertion rule |
| academic-research-skills | `academic-pipeline/agents/integrity_verification_agent.md` | adapted: five-type citation hallucination taxonomy and compound patterns |
| academic-research-skills | `academic-pipeline/references/ai_research_failure_modes.md` | adapted: seven failure modes and four outcomes |
| academic-research-skills | `academic-pipeline/references/plagiarism_detection_protocol.md` | adapted: grading table, self-reuse table, sampling priorities |
| academic-research-skills | `academic-pipeline/references/integrity_review_protocol.md`, `reproducibility_audit.md` | adapted: correction loop, scope-of-claim wording |
| academic-research-skills | `shared/bibliographic_integrity_signals.md`, `shared/artifact_reproducibility_pattern.md` | adapted: epistemic boundary of signals and of configuration locks |
| academic-research-skills | `academic-pipeline/references/claim_audit_calibration_protocol.md` | read only |

## What was taken versus adapted

Concepts and checklists were rewritten in plain prose. Nothing was copied verbatim.

## What is original

- `scripts/integrity_tools.py` (claims ledger extractor, ledger validator with
  verbatim quote check, headline-number check, shared word-run finder) and its
  tests and example under `assets/` and `tests/`.
- The six-check structure, the ledger columns, and the report layout.
- The own-results check and cross-section drift procedure.

## Left out

- The passport, JSON-schema and byte-span evidence-row runtime, hash binding,
  checkpoint state machine and cache layers.
- Stage numbering and mandatory pipeline gates; `paper-pipeline` routes instead.
- The judge-calibration gold set and error-rate thresholds.
- Scope-conformance, novelty-classification and revision-evidence advisories as
  separate phases (folded into severity `advisory` and the strength ladder).
- Tortured-phrase list tooling and Semantic Scholar client scripts; bibliography
  work belongs to `reference-verifier`.
- Case studies and literature statistics from the source.

## Chain integration (2026-11)

- Core procedure step 4 and references/claim-own-evidence.md: when a claim ledger from result-to-claim exists, link each own-results sentence to its research claim and treat the row's verdict as a ceiling.
