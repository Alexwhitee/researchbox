# Protocol design

## Contents
1. What the protocol and the config are
2. Procedure for turning a proposal into confirmed rules
3. `screening_protocol.md` skeleton
4. Boundary cases
5. `screening_config.json` fields
6. Output checklist

The protocol file is sent verbatim to every reviewer, so write it for a careful reader who knows
nothing about the project: complete sentences, examples, no internal shorthand. Keep it under
about 1,500 words; long protocols cost tokens on every batch and hide the important rules.

## 1. What the protocol and the config are

Two files the rest of the pipeline applies mechanically:

- `screening_protocol.md`: the text every reviewer receives verbatim.
- `screening_config.json`: codes and their order, core criteria, personas, seeds, QC keyword
  groups, models. Starting point: `assets/templates/screening_config.template.json`. A worked pair
  for a fictional diagnostic-accuracy review is in `assets/examples/`.

This step runs in the main session, in conversation with the user. Nothing is screened until the
user confirms both files.

Inputs the user may have: a proposal (.docx: extract the text with a zip reader or pandoc; PDF:
read it), a PROSPERO record, grant text, or criteria in their head. Optional: known eligible
studies (seeds), the databases searched, language and date limits, the expected number of
included studies.

## 2. Procedure

1. **Name the review type**, because it fixes which elements the criteria need:

   | Review type | Framework | Elements |
   |-------------|-----------|----------|
   | Intervention | PICO(S) | population, intervention, comparator, outcomes, study design |
   | Diagnostic test accuracy | PIRD / PICO-D | participants, index test, reference standard, target condition |
   | Prognosis / prediction | PICOTS | population, index factor or model, outcome, timing, setting |
   | Exposure / aetiology | PECO | population, exposure, comparator, outcome |
   | Qualitative | SPIDER or PICo | sample, phenomenon of interest, design, evaluation, research type |
   | Scoping | PCC | population, concept, context |

2. **Copy the criteria from the source.** Keep the source's wording where it is precise. Never
   invent a criterion the source does not support. If one is needed but missing (for example, the
   source never says whether animal studies count), write it as `[proposed]` and ask the user.
   Unconfirmed criteria never reach the reviewers.
3. **Split each criterion by stage.** Decide what can be judged from a title/abstract and what
   only the full text can settle (reference-standard details, follow-up length, outcome data
   availability, 2x2 data). Full-text-only items go in their own list with the explicit sentence
   "must not be used to exclude at the title/abstract stage".
4. **Write operational definitions for every fuzzy concept** (for example "inflammatory
   biomarker", "older adults", "digital intervention"). Three lists work best: counts as, does
   not count on its own, exceptions that are unclear. This is where two reviewers most often
   diverge, so spend the effort here.
5. **Choose the core criteria**, usually two: the elements that make a record topically relevant
   (typically population plus intervention, index test or exposure). They define when "unclear"
   is allowed and feed the adjudicator's tie-break.
6. **Order the exclusion codes** so the cheapest, most objective checks come first: publication
   type, then non-human, then population, intervention/index test/exposure, comparator, outcome
   or target condition, design, other. Keep to eight codes or fewer. The order is the checking
   order, and it is what makes two reviewers give the same reason for the same record.
7. **List typical "unclear" situations** for the topic (subgroup might exist, specimen not
   stated, no abstract but a promising title).
8. **Place every limit.** Language, date, publication status: state whether each is a
   title/abstract criterion, a full-text criterion, or only flagged. Language is usually only
   flagged (`languages_allowed`), because abstracts often exist in English.
9. **Ask for seed studies**: 3 to 5 studies the team already knows are eligible (DOI or PMID).
   They test the search and the rules. If none are known, record that; the pilot then relies on
   conflict review alone.
10. **Draft near-miss keyword groups** (`qc.near_miss`): one group per core criterion, each a list
    of regular expressions covering synonyms, abbreviations and spelling variants. An excluded
    record that matches every group gets a second look.
11. **Write two personas**: A a content expert for the topic, B a methodologist for the review
    type. Different lenses make the two decisions more independent.
12. **Write 4 to 6 boundary cases** (section 4) and agree them with the user.
13. **Pre-commitment paraphrase.** Restate the rules in plain language in the user's language,
    then ask at most five open questions. Update the files from the answers.
14. **Confirm and freeze.** Put version and date in the protocol header and start an empty
    amendment log. Any later change is an amendment: date, reason, and which records must be
    screened again.

## 3. `screening_protocol.md` skeleton

```markdown
# Screening protocol: title/abstract stage
Version 1.0, confirmed by <name> on <date>. Source: <proposal / PROSPERO CRDxxxx>.

Review (<review type>): "<title>".
Question: <one sentence>.

## Eligibility (full protocol)
- Population: ...
- Intervention / index test / exposure: ...
- Comparator: ...
- Outcome / target condition: ...
- Design: ...
- Full-text-only criteria (<list>) must NOT be used to exclude at this title/abstract stage.

## "<fuzzy concept>" (interpret broadly at screening)
Counts: ...
Does not count on its own: ...
Exception, treat as unclear: ...

## Decisions
- "include" (code INC): <what must be clearly met on the title/abstract>.
- "unclear" (code UNC): plausibly eligible but the title/abstract is insufficient, for example:
  (a) ... (b) ... (c) no abstract, but the title suggests <core criteria>.
- "exclude": give ONE code, the first criterion that clearly fails, checked in this order:
  - E1 publication type: <list>.
  - E2 not human: animal studies, in vitro only.
  - E3 population: ...
  - E4 intervention / index test / exposure: ...
  - E5 comparator: ...
  - E6 outcome / target condition: ...
  - E9 other reason (explain).

## Principles
- Sensitive: missing an eligible study is worse than an extra full-text check; when in doubt, "unclear".
- Decisive: most records are clearly irrelevant; "unclear" only when <core criteria> are plausibly met.
- Judge content, not language. Use the publication type in the record header for E1.

## Amendment log
| Date | Change | Reason | Records to re-screen |
|------|--------|--------|----------------------|
```

Full-text protocol: copy the file, drop the "unclear" examples and the full-text-only list, add
the full-text-only criteria to the eligibility list, and state that "unclear" means information
missing from the report (awaiting classification). Keep the same codes and order where possible so
reasons stay comparable between stages; if the full-text codes differ, list them in
`ft_exclusion_codes`.

## 4. Boundary cases

Write 4 to 6 synthetic records (label them synthetic) that sit on the edges of the rules, with the
expected decision and code, and agree them with the user before the pilot:

```markdown
### Boundary case 3 (synthetic)
TI: Urinary NGAL and KIM-1 in infants after congenital heart surgery
AB: Infants (n=60) had urinary NGAL measured at 0, 2 and 6 h; AKI occurred in 18.
Expected: include (INC). Children after cardiac surgery, urinary NGAL, AKI as outcome.
Tests: whether "infants" is read as children.
```

A useful set: one clear include, one unclear (core criteria plausible, key detail missing), one
title-only record, one that fails the first code in the order, and one that fails a later code
while looking relevant. If the user disagrees with an expected decision, the rules need rewording.

## 5. `screening_config.json` fields

Every field has a default except the ones marked required.

| Field | Meaning | Default |
|-------|---------|---------|
| `review_title` | short title for logs | "" |
| `exclusion_codes` (required) | list of `{code, short, label}`; list order is the checking order; `code` like `E1`, never `INC` or `UNC` | generic E1 to E6, E9 |
| `ft_exclusion_codes` | separate list for full text, if different | same as above |
| `core_criteria` | 2 or 3 short phrases; gate for "unclear" and the adjudicator's tie-break | population, intervention/index test |
| `personas.A`, `personas.B` | one sentence each: content expert, methodologist | generic |
| `conflict_policy` | `adjudicate` (third reviewer) or `liberal` (either advance is enough) | adjudicate |
| `qc.near_miss` | `{group: [regex, ...]}`; an exclusion matching every group is rechecked | {} |
| `qc.random_exclusion_sample` | joint exclusions the senior reviewer rechecks (required; minimum 20, all when fewer) | 100 |
| `qc.random_seed` | seed for that sample, so it is reproducible | 2026 |
| `qc.policy` | `advance` (QC advance wins) or `flag` (listed only) | advance |
| `seeds` | `[{label, doi, pmid, title}]` known eligible studies | [] |
| `languages_allowed` | languages that pass without a flag; others are flagged, not excluded | [] |
| `models` | per role: `A`, `B`, `ADJ`, `QC`, `FTA`, `FTB`, `FTADJ` (a model alias, or "" for the session model; the cost check lists any override) | one mid-tier model for every role |
| `model_labels` | exact model names for the methods text, per role | placeholders |
| `agent_type` | subagent that runs the reviewers, as listed by the host; "" uses a default subagent | "" |
| `batching.max_records` / `max_chars` / `wrap` | batch size limits and line wrap | 50 / 90000 / 150 |
| `dedup.doi_title_guard` | a shared DOI merges records only if titles are compatible | true |
| `read_limit`, `grep_after` | Read call size and Grep context lines | 900, 60 |

Regular expressions in `qc.near_miss` are Python syntax and case-insensitive; escape backslashes
in JSON (`"\\bNOA\\b"`).

## 6. Output checklist

- [ ] Review type, question and framework stated
- [ ] Every criterion marked title/abstract-assessable or full-text-only
- [ ] Operational definitions for every fuzzy concept
- [ ] Core criteria named (2, rarely 3)
- [ ] Exclusion codes listed in checking order, each with examples
- [ ] Unclear situations and the no-abstract rule written out
- [ ] Limits placed (criterion, full-text criterion, or flag only)
- [ ] Seeds, near-miss groups, personas and models in the config
- [ ] Boundary cases agreed with the user
- [ ] User confirmation recorded (version, date)
