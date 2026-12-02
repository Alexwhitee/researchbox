# Submission target discovery for CS papers

Use this branch when the author wants a venue shortlist and has no fixed target. If the author named a target and wants its rules, enter the existing compliance stage.

1. Derive a compact manuscript profile from supplied material. Record task, intended contribution, audience, evidence already in hand and author constraints such as timing, fees or publication type. Keep intended and demonstrated contributions distinct.
2. Use `literature-search` with discriminating topic queries to find recent closest papers. Prefer proceedings or publisher records for positive publication precedents. Use OpenReview records only to the extent their outcome, edition and track are known. Distinguish online preprints, workshop publications and the main track. Conferences are the usual first search, with journals considered alongside them.
3. Read the official source for the exact conference edition and track or for the journal and article type. Record the scope match, date, accepted article type and limits relevant to the author's constraints. Use prior editions only as historical context. For journals add fees or indexing when sourced. A name, broad category or metric alone supplies no scope evidence. When live sources are unavailable, use supplied dated records and mark current checks unverified.
4. Report at most five candidates. For each give edition and track or article type, reason for fit, official link and date, one or more recent similar papers when available, and checks still pending. Prioritize conferences within each evidence class. Include one suitable journal if it is supported at least as well as the last conference candidate. Separate an unsuccessful retrieval from a completed search with no matches. The author chooses the target. Record the chosen edition or journal in `PIPELINE.md` and hand it to `venue-compliance`. Use the experiment planning venue evidence mode afterward if needed.

## Local evidence check

The optional script formats and checks observations collected above. It does not fetch URLs or assess scientific fit. Save an input JSON object with `profile`, overall `search` source status and `venues`.

- `profile` needs `topic` and `contribution`. Add author constraints or evidence when available.
- A source check provides `status`. `verified` also needs `url` and ISO `date`. `no_match` and `unverified` need `reason`. Use `no_match` only for completed checks that returned nothing relevant.
- Each venue has `kind` (`conference` or `journal`), `name`, and `identity` (canonical series name or journal identity resolved from name and ISSN where known). Add `edition` and `track` for conferences, or `article_type` for journals. Mark past editions used only as context with `historical: true`. Provide `fit` (`match/mismatch/uncertain`), `reason`, `official`, and `precedents`. Confirmed fit assessments require the `summary` of a verified official source. Verified precedents supply `papers`, each with `title` and `url`. Verified `journal_metadata` must contain `fees` or `indexing`.

```bash
python scripts/venue_candidates.py --input venue-evidence.json
```

Output contains a shortlist and an audit trail including excluded and unresolved venues. Candidates supported only by one source class stay provisional. Venue evidence supports fit and requirements checks. It does not estimate manuscript quality or acceptance odds.
