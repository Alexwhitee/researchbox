# Second opinion

## Table of contents

1. Why an independent reader
2. What may and may not be passed to the second reader
3. Backends
4. Fallback and disclosure
5. Acceptance rule

## 1. Why an independent reader

The model that wrote the experiment code shares its blind spots with its own audit. A reader that forms a
view from the primary artifacts, without the executor's framing, is the best available check. The executor
collects file paths and sets the task; the second reader reads and judges.

## 2. What may and may not be passed to the second reader

May be passed: the role ("audit as an integrity reviewer"), the objective, the file paths, structural
metadata (how many files, where results live) and venue constraints.

Must not be passed: the executor's summary or paraphrase of file contents, its interpretation of results,
its recommendations or suspected causes, bullet points of key findings, leading questions ("is this fine?"),
earlier rounds' feedback, or a description of what was changed since the last round. Any of these makes the
second reader evaluate the executor's framing instead of the work.

## 3. Backends

Any independent reader will do: a different model family reached through whatever tool the environment
offers, a fresh session with no access to the executor's notes, or a human collaborator. Give it the checklist
in `integrity-checklist.md` (A to F) and the file paths, ask for PASS, WARN or FAIL per check with `file:line`
evidence, and ask it to start from the assumption that the evaluation is compromised somewhere and to
trust nothing it has not read itself.

No particular vendor, tool or server is required by this skill.

## 4. Fallback and disclosure

If no independent reader is available, run a second pass in a fresh context: reread the raw files with the
checklist only, without the first pass's conclusions in view, and write down any disagreement. Then state
in the report, in these words or similar: "Second opinion: self-review in a separate pass, not independent."
A report without this line is read as an independent review, so never omit it.

If an independent reader was asked and did not answer, the status is `REVIEW_UNAVAILABLE`, not PASS.

## 5. Acceptance rule

A repeated audit does not become more trustworthy by being rerun until it passes. A verdict is accepted
from the actual reader that produced it, once, on the files as they were; a rerun is justified only when the
results or code changed. A loop that drives toward a clean report and then accepts it is self-acquittal.
