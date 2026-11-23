# Venue profile template

Copy this block into the working notes for one submission and fill every field from the
official call for papers, author kit, or journal instructions. A field whose source was
not read stays `UNKNOWN`. Never fill a field from memory or from a "usual" value.

## Profile

```text
venue / track / year:
stage:                      anonymous | camera-ready | checklist | final-package | journal-submission | revision
official sources read:      <URL or local file, with the date read>
template / class file:      <e.g. style file name and version>

PAGES
  main-text limit:          <number or UNKNOWN>
  references counted?:      yes | no | UNKNOWN
  content appendix counted?: yes | no | UNKNOWN
  supplementary material:   inline | separate file | forbidden | UNKNOWN
  camera-ready extra pages: <number or UNKNOWN>

ANONYMITY
  review model:             double-blind | single-blind | open | UNKNOWN
  author block:             <what the source says>
  self-citation rule:       <what the source says>
  code / data links:        <anonymous hosting required? what the source says>
  metadata rule:            <PDF metadata, EXIF, etc.>

REQUIRED FORMS AND DECLARATIONS
  reproducibility checklist: required | not required | UNKNOWN ; embedded | separate | UNKNOWN
  ethics / impact statement: required | optional | UNKNOWN ; placement <...>
  limitations section:       required | optional | UNKNOWN
  AI / LLM-use disclosure:   <what the source says, or UNKNOWN>
  conflict-of-interest, data availability, code availability, funding: <required? where?>
  author contribution / ORCID / cover letter (journals): <required?>

FILES
  figure formats:           <allowed list from source>
  fonts / PDF constraints:  <from source>
  archive rules:            <naming, size cap, required files, from source>

DEADLINES
  abstract / full paper / supplement / camera-ready: <dates and time zone, from source>
```

## How to fill it

1. Find the official call for papers or instructions for authors for this exact
   venue and year. Template files found on third-party sites are frequently stale.
2. Record the source next to each field when it differs from the main page.
3. For a field the official page does not state, write `UNKNOWN` and carry that
   status into the report as `NEEDS_POLICY`. Do not carry a number over from last
   year's call.
4. Date the profile. Rules change every cycle, so a profile older than the current
   call is a draft, not a source.

## Status vocabulary used in reports

| Status | Meaning |
|---|---|
| `ERROR` | Evidence (file, line, or PDF) shows a violation of a hard rule that applies at this stage |
| `WARNING` | Recommendation not met, readability risk, or a hit that needs human confirmation |
| `NEEDS_POLICY` | The answer depends on venue policy that is missing, stale, or unclear |
| `NOT_CHECKED` | A required artifact was not supplied, or a manual check has not been done |
| `PASS` | The rule was checked against the artifact it needs and held |

A missing PDF makes every PDF item `NOT_CHECKED`. A missing policy makes page-limit,
supplement, and checklist items `NEEDS_POLICY`. The overall report is never `PASS`
while any applicable item is `ERROR`, `NEEDS_POLICY`, or `NOT_CHECKED`.

Source: status model adapted from Great-AAAI-Writing-Skills `modules/review/03-aaai-format-compliance.md`
(MIT).
