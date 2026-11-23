# Reproducibility and AI-assisted-research failure modes

## Table of contents

1. Reproducibility statements versus artifacts
2. What a lock of configuration can and cannot promise
3. The seven failure modes
4. Outcomes per mode
5. Citation hallucination patterns
6. Bibliographic signals

## 1. Reproducibility statements versus artifacts

Every sentence of the form "code is available", "we release", "we used seed 42",
"averaged over N runs", "hyperparameters in Appendix B" is a claim. Check each:

| Statement | Evidence to ask for |
|---|---|
| code or data available | a working link or archive that opens; for anonymous submission, an anonymised mirror |
| seeds and run counts | run directories or log entries equal in number to the stated count |
| hyperparameters in Methods | the same values in the run config or script, not a plausible version |
| environment (versions, hardware) | a lock file, requirements file, or logged versions |
| preprocessing steps | the script that does them, in the order described |
| dataset sizes and splits | counts printed by the pipeline, not typed from memory |
| "we release the benchmark" | the files exist; a licence or terms note if data is third-party |

Record `read_scope: own-results` and the artifact in the ledger. Missing artifact:
`cannot-check`. A statement that promises release must not be written in past tense
until the release exists.

## 2. What a lock of configuration can and cannot promise

Recording model name, tool versions, prompts, data manifests and retrieval
protocol versions documents a run so divergence can be investigated. It does not
make LLM output byte-reproducible: weights change behind a model id, live APIs
return different answers on different days, and late prompt changes are not
captured. If the paper used an LLM or live retrieval in its pipeline, require the
stated limit in the text, never a determinism claim.

## 3. The seven failure modes

These look like competent work, which is why each is asked about explicitly.

1. **Implementation bug passing self-review.** Plausible but wrong numbers.
   Ask: is there a saved log or script run behind every number, with clean exit
   and no warnings? Are effect sizes suspiciously round, or error bars
   identical across conditions?
2. **Hallucinated citation.** Nonexistent, mis-attributed, or mashed-up
   reference. Route the bibliography to `citation-checker`; use section 5 here
   for the patterns.
3. **Hallucinated experimental result.** A number no run produced. Ask for the raw
   numbers behind every "X percent improvement", the saved table behind each
   table in the draft, and whether "N seeds" matches the runs that exist.
4. **Shortcut reliance.** Real result from a spurious feature. Ask: is there a
   control that removes the obvious shortcut, does the ablation ablate the claimed
   mechanism rather than incidental settings, is the baseline strong enough that
   winning needs the mechanism and not just more compute? Flag-only: prepare the
   ablation.
5. **Bug reframed as insight.** An unexpected result written up as a finding. Ask
   about "surprisingly", "unexpectedly", "counterintuitively": did it appear on
   the first run, does any literature predict the opposite, has it been
   reproduced from scratch in a fresh environment?
6. **Methodology fabrication.** Methods text describing what a reasonable
   experiment would be rather than what ran. Check every number in Methods
   against the run config, every preprocessing step against code, and any past
   tense for steps that were not run.
7. **Frame-lock.** An early wrong commitment never revisited. Ask whether the
   author would frame the question or method differently now, and watch for "in
   hindsight" or "we later realised" in the Discussion.

## 4. Outcomes per mode

For each applicable mode record one of:

- `clear`: evidence that the mode does not apply (state the evidence);
- `suspected`: a detection question came back concerning (state which);
- `insufficient evidence`: cannot be ruled in or out without logs or configs the
  author has not supplied;
- `not applicable`: only modes 1, 3, 5, 6, and only when the author states there
  were no experiments and the draft does not present any as run by the author.
  If the draft presents experiments as run, the statement and the draft disagree:
  modes 3 and 6 become `suspected`.

Treat any `suspected`, and `insufficient evidence` on modes 1, 3, 5, 6, as a
finding the author must resolve or consciously accept before submission. Mode 4
is flag-only. Modes 2, 4 and 7 can proceed with a warning when evidence is
insufficient and be rechecked.

## 5. Citation hallucination patterns

A fabricated reference is often partly real. Check all fields against one
source, never field by field against different ones.

| Pattern | What it looks like |
|---|---|
| total fabrication | title, authors and venue all invented |
| plausible author or venue | real scholars or a real journal attached to a paper they did not write |
| incomplete | no DOI, vague pages, no volume |
| mashup | real fragments from two or three works blended into one entry |
| subtle distortion | correct work with the wrong year, swapped venue, or expanded initials |
| DOI misdirection | a DOI that resolves to a real but unrelated paper |

An entry with no DOI, volume and pages deserves a deeper look, and "hard to
verify" is not a pass: unread means unverified. The reference-level work belongs
to `citation-checker`; this check asks only whether a claim rests on such an
entry.

## 6. Bibliographic signals

Retraction status, tortured-phrase list matches, and resolver results are
signals with a source and a date. A match means "needs review", not a finding of
origin or intent, and a zero-match result means only that nothing matched on what
was checked. Record the list or resolver name, the date, and what was checked, and
never render an unchecked entry as clean.
