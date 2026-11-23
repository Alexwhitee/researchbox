# Provenance: submission-package

## Sources

| Project | Path | Used for |
|---|---|---|
| academic-research-skills | `academic-paper/references/disclosure_mode_protocol.md` | use-ledger fields, category and operation sets, REQUIRED/NOT REQUIRED/UNKNOWN decision, halting rules, never-hard-code-a-tool and no-placeholder rules |
| academic-research-skills | `academic-paper/references/venue_disclosure_policies.md` | per-venue source, location, required elements, prohibited uses, and access dates (ICLR, NeurIPS, ACL, EMNLP, Nature, Science, Frontiers, PLOS, ICMJE, NEJM, BMJ, JAMA, The Lancet) |
| academic-research-skills | `academic-paper/references/policy_anchor_table.md` | IEEE and Nature verbatim quotes and the copyediting carve-out semantics |
| academic-research-skills | `academic-paper/references/credit_authorship_guide.md`, `templates/credit_statement_template.md` | CRediT roles, ICMJE criteria, authorship versus acknowledgements, publisher CRediT table |
| academic-research-skills | `academic-paper/references/funding_statement_guide.md`, `templates/funding_statement_template.md` | statement shapes, funder verbatim examples, funding versus COI |
| academic-research-skills | `academic-paper/references/journal_submission_guide.md` | cover letter structure, data availability shapes |
| academic-research-skills | `academic-paper/references/anti_leakage_protocol.md`, `commands/ars-disclosure.md` | read for the principle that facts come from the author's materials, not model memory; no text taken |

## What was taken, adapted, original

- Taken in condensed form: the venue rows in `venue-policy-anchors.md`, with the source file's access dates, quotes kept as quotes. The access dates are the source database's, not re-verified here.
- Adapted: the disclosure procedure (ledger, operation classification, decision, halting), the CRediT role set, funding and data statement shapes, the cover-letter structure.
- Original: the SKILL.md workflow, the author-confirmation boundary, the policy-anchor caveats, `scripts/check_statement.py`, its tests, and the assets skeletons.

## Left out

- The source's machine-checked schemas, per-field 16-row anchor matrices, PRISMA-trAIce anchor, and renderer rules: too tied to its own pipeline.
- Chinese-language publisher policies (Chinese Nursing Journals Publishing House, International Eye Science) and Chinese or Taiwan-specific funder formats and CRediT romanisation: out of scope for an English-only project.
- Source venue and journal lists specific to higher-education research, and the source's response-letter sample (covered by `rebuttal-writer`).

## Known gaps

- AAAI, CVPR, ICML, and other venues are not in the source database; the skill asks for the official call.
- The IEEE row has no URL in the source; the user must find the current IEEE author-centre page.
- Funder disclaimers and publisher CRediT stances are as the source recorded them and may have changed.
