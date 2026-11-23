# Checklists and declarations audit

## Table of contents

1. What this audit does and does not do
2. Event policy first
3. Audit procedure
4. Consistency classes
5. Worked example: AAAI-27 reproducibility checklist
6. Evidence claims in availability statements
7. Cross-document consistency
8. Report shape

## 1. What this audit does and does not do

Venues ask for forms: reproducibility checklists, ethics or impact statements,
limitations sections, data and code availability statements, sometimes AI-use
disclosure. This audit checks that the form is filled in as the venue requires, that
answers are legal values, that conditional branches are consistent, and that each
answer is supported by the paper or the supplied artifacts.

It does not compute a completeness score, a pass rate, or a compliance percentage.
An honest `no` or `partial` is a legal disclosure, not a defect. A missing form is
judged against the venue's policy, never against what is usual.

## 2. Event policy first

Record before auditing: which forms this venue requires, in what packaging
(embedded in the main file, separate file, or form in the submission system), and the
official source. If the policy is not known, report `NEEDS_POLICY`. Never report a
missing form as a violation without a policy that requires it. Do not fill in any
declaration that requires a human fact (approvals, consent, funding, conflicts, AI
tool use); ask the author.

## 3. Audit procedure

1. Locate the form actually being submitted, not the blank template.
2. For each question, record: allowed answers, recorded answer, whether it applies
   (gate basis), evidence location in the paper or artifact, consistency.
3. Skip branches closed by a gate answer and record them as skipped, not as
   unanswered.
4. Never invent an answer from "common practice". Never treat a plan, an unreleased
   repository, or a promise of future release as current evidence.

## 4. Consistency classes

| Class | Meaning |
|---|---|
| `consistent` | the answer matches a located piece of evidence |
| `contradicted` | the answer conflicts with something visible in the paper; cite both places |
| `unverifiable` | the answer may be true but no supporting location was found; ask the author for one |
| `skipped` | the branch is closed by a gate answer |

Report `unverifiable` as unverifiable, not as `no`.

## 5. Worked example: AAAI-27 reproducibility checklist

The AAAI-27 Author Kit's `ReproducibilityChecklist.tex`, as read by
Great-AAAI-Writing-Skills, has 31 questions in four groups. Re-count against the
current Author Kit, since the file can change.

| Group | Questions | Gate |
|---|---|---|
| General paper structure | Q1.1 to Q1.3 | none |
| Theoretical contributions | Q2.1 to Q2.8 | Q2.1 `yes` opens Q2.2 to Q2.8 |
| Dataset usage | Q3.1 to Q3.7 | Q3.1 `yes` opens Q3.2 to Q3.7 |
| Computational experiments | Q4.1 to Q4.13 | Q4.1 `yes` opens Q4.2 to Q4.13 |

Filling rules from the source: replace only the `Type your response here` text after
each `\question{...}{...}`; do not edit the question text or options; each answer must
be one of the values listed for that question (`yes`, `partial`, `no`, `NA`; some
questions allow fewer, for example Q1.2 allows only `yes` or `no`).

Three terms that look alike are not the same thing. The checklist's "data appendix",
"appendix", and "code appendix" are artifact descriptions in the questions. They are
not automatically a content appendix of the paper and not automatically supplementary
material; where they are submitted is an event-policy question. "Will be released upon
publication" answers the future-release questions only; it does not answer the
"already included" questions.

## 6. Evidence claims in availability statements

Classify each statement as one of: released and link verified; planned release;
available on request or restricted; third-party resource; cannot be shared, with the
reason. Do not invent DOIs, licenses, approvals, or release dates. A project link does
not replace settings that the main text needs for a fair comparison.

## 7. Cross-document consistency

Model names, sample counts, denominators, metric directions, percentages, and compute
budgets must agree across main text, tables, figures, appendix, checklist, and
availability statements. Report a conflict with both locations; do not choose the
more flattering number. A link that could not be opened is "unverified".

## 8. Report shape

```text
Policy: forms required [..] | packaging [..] | source [..] | status confirmed/unresolved
Per-question table: ID | allowed answers | recorded | applies? (gate) | evidence | class
Needs the author: unfilled applicable items | illegal answers | gate contradictions |
                  contradicted answers | unverifiable answers
Verified fine: items whose fill, value, branch, and evidence all agree
Open: missing policy, missing artifact
```

Source: Great-AAAI-Writing-Skills `modules/review/05-aaai-reproducibility.md` (MIT) and
cvpr-paper-playbook `references/sources-and-reproducibility.md` (MIT).
