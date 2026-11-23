# Audit write-up and author sign-off

## Table of contents

1. Severity
2. Layout
3. Gate-style summary
4. Sign-off block
5. Correction loop

## 1. Severity

| Severity | Meaning | Examples |
|---|---|---|
| serious | blocks submission until fixed or consciously accepted | unsupported or distorted headline claim, abstract number absent from results, suspected fabricated result, verbatim reuse |
| medium | fix before submission | partial support with an overstated sub-claim, strength inflation, unbacked reproducibility statement |
| minor | fix when convenient | rounding mismatch, imprecise anchor, number with a missing unit |
| advisory | informational, never blocking | scope broader than the research question, absolute novelty wording the author may keep with justification |
| unresolved | could not be checked | unreadable source, missing artifact, version unidentified |

`unresolved` rows are listed in their own section and are never counted as clean.

## 2. Layout

1. Scope: files audited, sources and artifacts supplied, checks run and not run.
2. Ledger summary: rows by verdict and by high-impact tier, and how many were
   machine-extracted versus added by hand.
3. Findings, most severe first. Each: claim id, location, verdict, evidence
   pointer, one-line defect, smallest honest fix or wording proposal.
4. Failure-mode table: seven rows, each `clear`, `suspected`, `insufficient
   evidence`, or `not applicable` with its evidence.
5. Reuse screen: what was compared, runs found, readings.
6. Unresolved items and what the author must supply to close them.
7. Sign-off block.

## 3. Gate-style summary

For submission readiness, state one of:

- `no blocking findings in the checked population`: zero serious, zero
  unresolved on high-impact claims;
- `findings to resolve`: lists them;
- `not enough evidence supplied`: unresolved high-impact claims remain.

Always add: "covers the claims extracted and the sources and artifacts supplied;
uncited qualitative claims and unextracted claims were not checked." This is a
diagnostic, never a certificate of correctness.

## 4. Sign-off block

```
Author decisions
- C003 partial: [ ] accept proposed wording  [ ] revise differently  [ ] keep as is, reason: ...
- Failure mode 4 shortcut reliance: [ ] ablation added  [ ] will not add, reason: ...
Not checked: ...
Signed off by the author on: ...
```

Overrides are allowed when the author states a reason; record the reason with the
row. Never apply a fix without the author's choice.

## 5. Correction loop

After fixes, re-run `integrity_tools.py extract` on the revised draft, carry over
rows whose text did not change, and audit the new or edited claims in full. Repeat
up to three rounds; items still open after that go to the author as an explicit
list of unresolved decisions rather than being dropped. A revision can break an
earlier fix, so re-check abstract-to-results drift on every round.
