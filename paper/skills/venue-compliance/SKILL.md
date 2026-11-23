---
name: venue-compliance
description: >-
  Audits a manuscript against one venue's submission rules: builds a dated venue
  profile from the official call, checks template and format, scans for
  double-blind leaks, and audits checklists and declarations. Every item is
  reported as ERROR, WARNING, NEEDS_POLICY, NOT_CHECKED, or PASS, and unknown
  rules are never filled from memory. Includes a script-backed AAAI 2027 profile.
  Use when the user asks to check format compliance, anonymize a submission,
  verify page limits, audit a reproducibility checklist, or prepare camera-ready.
license: CC-BY-NC-SA-4.0
metadata:
  stage: submit
---

# Venue Compliance

## Overview

Desk rejections and last-day panics come from rules nobody wrote down: a banned
package, a name in a footnote, a checklist left on its placeholder text, a page
count that includes the wrong thing. This skill turns one venue's rules into an
explicit profile, checks the manuscript and its artifacts against that profile, and
reports what was actually verified.

It separates three things that are easy to blur: a rule the venue states (checkable),
a rule the venue has not been read for yet (`NEEDS_POLICY`), and an artifact the user
has not supplied (`NOT_CHECKED`). The overall result is never `PASS` while any
applicable item is in the last two states or is an `ERROR`.

Venue rules change every cycle. This skill carries one worked profile (AAAI 2027, as
read by an open-source project) and a template for any other venue. It never presents
a remembered limit as current.

## When to use

- The user is within days of a deadline and wants a format or template check.
- The user wants a double-blind scan before upload.
- The user asks whether a page limit, appendix, or supplement arrangement is allowed.
- The user has a reproducibility checklist, ethics statement, or availability
  statement to fill or audit.
- The user is packaging camera-ready files.
- A layout edit ("move this figure") needs to be confirmed on the compiled PDF.

## When NOT to use

- The user wants the science, argument, or writing judged. Use `review-simulator` (manuscript check mode)
  for a checklist-style audit or `review-simulator` for a simulated review.
- The user needs prose written or polished. Use `paper-writer` or `paper-polish`.
- The user needs citations verified. Use `citation-checker`.
- The user needs LaTeX built, converted, or debugged beyond a placement check. Use
  `latex-toolkit`.
- The user needs reviewer comments answered. Use `rebuttal-writer`.

## Core procedure

### Step 1: Fix the context

Record the venue, track, year, and stage (`anonymous`, `camera-ready`, `checklist`,
`final-package`, or a journal stage), and list the artifacts actually supplied: main
source, bibliography, figures, compiled PDF, build log, checklist, archive. Missing
artifacts are listed as missing, not assumed.

### Step 2: Build the venue profile

Fill `references/venue-profile-template.md` from the official call for papers or
author instructions for this exact venue and year. Report where each field came from.
A field the sources do not state stays `UNKNOWN` and becomes `NEEDS_POLICY`.

See: references/venue-profile-template.md

If the venue is AAAI 2027, start from the worked profile and still read the current
official Author Kit before trusting it.

See: references/aaai27-profile.md

### Step 3: Run the mechanical checks

For AAAI 2027 LaTeX sources, run the bundled checker. Resolve `scripts/` relative to
the directory containing this SKILL.md; do not assume a fixed install location.

```bash
python scripts/aaai27_check.py paper.tex --stage anonymous --pdf paper.pdf --log paper.log
```

Pass `--page-limit`, `--technical-appendix`, and `--checklist` only with values from the
profile. For any other venue there is no bundled rule file: apply the profile by hand
and, if the same rule set will be reused, write a rule file in the same JSON shape
(`id`, `stage`, `level`, `scope`, `source`, `rule`, and an `exception` or
`event_policy`) so every finding names the line of the official source it came from.

Run the anonymity scanner on source files for any double-blind venue:

```bash
python scripts/anonymity_scan.py paper.tex refs.bib --name "Author Name" --name "Lab Name"
```

### Step 4: Judge and read what scripts cannot

Scripts find candidates and regular-pattern violations. A human or model pass is
still needed for: whether a flagged URL or citation actually reveals identity,
title case, figure legibility after scaling, grayscale readability, rendered
citation punctuation, and everything that depends on a PDF that was not supplied.

See: references/anonymity.md

### Step 5: Audit forms and declarations

Check required checklists and statements against the venue's policy and against the
paper's own evidence. Do not answer a declaration that needs a human fact.

See: references/checklists-and-declarations.md

### Step 6: Confirm layout edits on the page

Any claim that a figure, table, or page count was fixed must rest on a re-read of the
recompiled PDF or the compile log.

See: references/layout-and-compile.md

## Output

```text
Venue compliance report
Context: venue/track/year | stage | profile date | policy sources
Artifacts: supplied [..] | missing [..]
Overall: ERROR | NEEDS_POLICY | NOT_CHECKED | WARNING | PASS (scoped to what was checked)

Findings (most severe first)
[ERROR] rule-id  location  what is wrong  | official source line  | minimal fix
...
Needs venue policy:  [item | what to look up]
Not checked:         [item | artifact needed]
Verified:            [item | how]
Scope note: <what this report does not cover>
```

Order findings `ERROR`, `NEEDS_POLICY`, `NOT_CHECKED`, `WARNING`, `PASS`. Quote the
rule id from the script or the profile so the user can trace each finding.

## Boundaries

- Never state a page limit, appendix rule, disclosure rule, or deadline that is not
  in a source read in this session. Say which official page to open.
- Never claim "compliant" or "ready to submit". Report which checks passed and which
  were not run.
- Never edit a venue's template or style file, and never swap a template for a newer
  one without the author's say-so; fetch an official template to a side location only
  when asked.
- Never fill an ethics, consent, funding, conflict-of-interest, or AI-use declaration
  on the author's behalf.
- Never upload, submit, or share the manuscript or reviewer material anywhere.
- Page counts come from a real compile, never from a guess.
