# Running the pipeline

## Contents
1. Setup
2. Running reviewer calls
3. Cost and batch size
4. Resume after interruption
5. Mode recipes
6. Review identity and protocol amendments
7. Failure paths

All commands run from any folder; `S` is this skill's `scripts/` folder. Python 3.9 or later,
standard library only. `pip install openpyxl` gives an Excel log instead of CSV files.

## 1. Setup

- Copy `assets/agents/screening-reviewer-agent.md` into `.claude/agents/` (one project) or
  `~/.claude/agents/` (all projects) and put `screening-reviewer-agent` into `agent_type` in the
  config. It has Read and Grep only, which keeps reviewers independent and calls cheap.
- An empty `agent_type` uses a default subagent: it works, but with more tools and overhead.
  A wrong name makes every call fail at once, which the pilot shows immediately.
- Without subagents only `quick` mode is honest (single-reviewer triage).

## 2. Running reviewer calls

There is no bespoke runtime. `build_prompts.py` writes one prompt file per reviewer call plus an
`index.json`, and the agent runs them with its own subagent tool.

1. `python $S/build_prompts.py ta --work W --protocol screening_protocol.md --config screening_config.json --jobs pilot`
   writes `W/prompts/ta_pilot_NN/` and prints the number of calls and the models. That is the
   cost estimate: show it to the user and wait for a clear yes before any fan-out.
2. For each entry in `index.json`, start one subagent (the reviewer agent) with the prompt
   "Read the file <prompt_file> and follow its instructions exactly." Run a few at a time. A fresh
   subagent per call is what keeps A and B blinded; never reuse one context for both.
3. Save each returned JSON as `W/decisions/<label with : replaced by _>.json`, holding
   `{"label": "<full label from index.json, including @context_id>", "decisions": [...]}`. The
   `@context_id` suffix ties the return to this review and protocol revision; do not remove it.
4. `python $S/merge_decisions.py --work W --from W/decisions --config screening_config.json`.
   Conflicts and missing IDs come back through `build_prompts.py ... --jobs pending`.

A reviewer that returns fewer decisions than records is retried on the missing IDs only. A
decision whose label and code disagree, or whose ID is not in its batch, is discarded by the
merger. Nothing is ever filled in by default.

## 3. Cost and batch size

- Title/abstract calls: about 2 per batch (A and B), plus one adjudication call per batch with
  conflicts, plus retries. With 50 records per batch, 10,000 records mean roughly 400 to 500 calls.
- Measure, do not guess: after the pilot, scale its token use by (total batches / pilot batches).
- Each call reads the protocol and rules (identical for every batch, placed first so providers can
  cache them) plus one batch file. Long protocols cost on every call.
- The default batch (50 records, at most 90,000 characters, lines wrapped at 150) fits one Read
  call. Lower `max_records` if reviewers often return fewer decisions than records.
- Full text: two calls per report plus adjudications. Reports are long, so use the stronger model
  for `FTA`/`FTB`.

## 4. Resume after interruption

Usage limits, closed sessions and failed agents are normal on long runs:

1. `merge_decisions.py --from W/decisions`: everything returned so far is kept; the earliest valid
   decision per record and role within the current review revision wins. Results bound to another
   review or revision are rejected even if batch and record IDs match.
2. `build_prompts.py ta --jobs pending` schedules only what is missing: whole batches when a
   reviewer never ran, ID subsets when a reviewer skipped records, and open conflicts. It checks the
   pilot gate whenever those jobs reach outside the batches in `pilot_batches.json`.
3. Repeat until the merge prints "complete".

## 5. Mode recipes

**protocol**: see `references/protocol-design.md`; ends with the user's confirmation.

**quick**: no scripts. Apply the decision procedure and answer with the table in
`references/decision-rules.md`. Offer the full pipeline if more records follow.

**pilot**: `prepare_records.py --inputs EXPORTS --work W --config screening_config.json`, then
`build_prompts.py ta --jobs pilot` (a spread of batches plus every seed batch; `--pilot-n` or
`--batches` to change). The team labels the same records independently in `pilot_labels.csv`
(`id,d,code,why,by`) without seeing AI decisions. Run the calls, then
`merge_decisions.py --pilot-labels pilot_labels.csv` and report per `references/quality-control.md`.
Amend and re-pilot until every labelled record has been compared, the AI missed none of the records
the team advanced, and the user gives the go-ahead.

**ta-screen**: `build_prompts.py ta --jobs all` (refused without a passing `pilot_check.json`;
`--jobs pending` also checks the gate for jobs outside the pilot). Then merge, `--jobs pending`
until screening is complete, `--jobs recheck` for the required QC recheck of joint exclusions,
merge again until it prints "complete", `overrides.csv` for the team's decisions, `build_outputs.py`.

**ft-screen**: `prepare_fulltext.py --work W --pdf-dir PDFS --config screening_config.json` (name
PDFs by record ID when possible, or give `--map`; missing ones are "reports not retrieved").
Preparation waits for every title/abstract decision and QC recheck. Write the full-text protocol,
then `build_prompts.py ft --jobs all`, run the calls (each reviewer reads one PDF), then
`merge_decisions.py --stage ft`, `--jobs pending` until complete, `build_outputs.py --stage ft`. It
also checks that the current advances equal retrieved plus not-retrieved, with no overlap. Changing
a title/abstract decision invalidates `ft_preparation.json`: prepare again and regenerate.

**adjudicate** (a human screening set with conflicts, for example a Rayyan or Covidence export):
export the conflicting records with titles and abstracts, `prepare_records.py` into a new work
folder, `build_prompts.py ta --jobs recheck-all --pilot-override "<reason the team asked for an audit>"`,
run the calls, `merge_decisions.py --audit`. `audit_report.csv` holds an independent AI third
opinion per record for the team to weigh; it does not decide.

**audit** (double-check exclusions): the same recipe on the excluded set. `audit_report.csv` lists
first the records the senior reviewer would advance.

**report**: `build_outputs.py` (and `--stage ft`), then `references/reporting-and-handoff.md`.

## 6. Review identity and protocol amendments

`prepare_records.py` creates a distinct review ID even when two reviews use identical record IDs.
`build_prompts.py` registers a protocol, config and dataset revision in `review_state.json`. Labels
and the prompt index carry its `@context_id`; the merger checks it before using any decision, and
`decision_audit.json` retains accepted and rejected results.

Configuration identity is specific to each stage: effective exclusion codes and prompt wording, core
criteria, A and B personas, that stage's role models and agent type. Title/abstract also binds
conflict policy, QC selection and policy, and batch reading limits. Updating reporting-only fields
(`model_labels`, `review_title`, language flags) preserves decisions and a passing pilot. Changes to
the prepared records or batch membership change the dataset identity.

After editing the confirmed protocol or screening settings, regenerate pilot prompts on the recorded
batches. This archives the previous decisions, agreement and QC state in `revision_history.json` and
starts a new revision; old exclusions cannot overrule new decisions. Re-pilot and re-screen the
current revision, because an amendment can change eligibility throughout the dataset. A merge can
also activate the revision with `--protocol <confirmed protocol>`; changed screening inputs without
regeneration refuse to merge.

Pilot scope stays fixed across retries and amendments. Widening it requires
`--pilot-override "<reason>"`, which is recorded and reported in the methods text. A passing
`pilot_check.json` authorizes only its recorded revision and unchanged label file.

Work folders from older runs without identities: regenerate the prompts (or merge with `--protocol`)
to register the current revision, verify the old files belong to this review, then import them with
`--legacy-import-reason "<reason>"`; the reason is recorded in `decision_audit.json`. This flag never
accepts a result already bound to another review or revision.

## 7. Failure paths

| # | Situation | Recovery |
|---|-----------|----------|
| F1 | Protocol vague, contradictory or missing a criterion | Ask targeted questions (at most five at a time); mark inferred items `[proposed]`; nothing is screened until confirmed |
| F2 | Seed study not in the search results (`prepare_records.py` prints "NOT FOUND") | Search problem: fix the strategy and re-export before screening |
| F3 | Seed study excluded in the pilot | Read both reasons, amend the definition or code wording, re-pilot the same batches |
| F4 | Export format misread, or counts differ from the database's total | Re-export as RIS or MEDLINE; `--db "file=Database"` for labels; reconcile counts before screening |
| F5 | A reviewer returns fewer decisions than records | Retry the missing IDs; later `--jobs pending`; lower `max_records` if frequent |
| F6 | Malformed decisions (label and code mismatch, IDs from another batch) | Discarded by design, then retried; many in one batch: inspect that batch file |
| F7 | Every call fails at once | Usually a wrong `agent_type` or model alias: fix the config, regenerate, rerun the pilot |
| F8 | Usage limit or closed session mid-run | Merge everything so far, then `--jobs pending`; nothing is defaulted or lost |
| F9 | Many conflicts, or a criterion read two ways | Add a definition or example to the protocol (amendment), re-pilot |
| F10 | "unclear" share far above expectations | Tighten the core-criteria gate; check for a systematically missing field such as abstracts |
| F11 | QC advances many rechecked exclusions | Exclusions are unreliable: find the pattern, amend, re-screen the affected batches |
| F12 | Criteria change after screening started | Amendment log entry; decide which records the change can flip; re-screen those; never mix old and new rules silently |
| F13 | Prepared work folder would be overwritten | Use a new `--work` folder; `--force` only when no decisions exist, since IDs would change |
| F14 | PDFs not matched at full text | Rename PDFs with the record ID or give a `--map` CSV; truly unobtainable reports go in the PRISMA "not retrieved" box |
| F15 | No subagents available | Offer `quick` mode (single-reviewer triage, disclosed as such) |
| F16 | Pilot incomplete, or it excluded a record the team advanced | `--pilot-labels` prints "STOP"; full run and pending jobs outside the pilot refuse. Finish every labelled record or amend the protocol and re-pilot. Start anyway only if the user decides, with `--pilot-override "<reason>"` |
| F17 | Screening done but numbers still provisional ("PENDING QC") | Run `build_prompts.py ta --jobs recheck`, then merge again |
