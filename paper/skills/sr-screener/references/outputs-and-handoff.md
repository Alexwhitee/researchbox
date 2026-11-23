# Outputs and hand-off

## Contents
1. Outputs
2. PRISMA 2020 numbers
3. Methods text and AI disclosure
4. Reference-manager import
5. Hand-off to later skills

## 1. Outputs

Produced by `python $S/build_outputs.py --work W --out OUT --config screening_config.json`
(`--stage ft` for full text, `--tag-keywords` for Zotero-style keyword grouping):

| File | Purpose |
|------|---------|
| `TA_screening_log.xlsx` (CSV files when `openpyxl` is missing) | Summary, advanced records, all records with both reviewers' reasons, conflicts, pending, QC and overrides |
| `TA_1_include.ris`, `TA_2_unclear.ris`, `TA_3_exclude.ris` | import into EndNote or Zotero; Label = decision, note = reasons |
| `TA_prisma_counts.md` / `.json` | PRISMA 2020 numbers and a Mermaid flow diagram |
| `TA_methods_selection.md` | methods paragraph and AI-use statement with `[TO COMPLETE]` slots |
| `TA_literature_corpus.yaml` | advanced records as `literature_corpus[]` entries |

Full-text runs write the same set with the prefix `FT_`.

Check completeness first: `merge_decisions.py` must print "complete". With pending records,
`build_outputs.py` still writes a provisional log but no methods text. Do not report provisional
numbers as results.

## 2. PRISMA 2020 numbers

| PRISMA flow box | Source |
|-----------------|--------|
| Records identified from each database | `identification.json` `by_database` (raw records per export) |
| Duplicate records removed | `duplicates_removed` |
| Records screened | unique records with valid current final decisions |
| Records excluded | final title/abstract exclusions (the code breakdown is optional in PRISMA) |
| Reports sought for retrieval | records advanced (include plus unclear) |
| Reports not retrieved | `ft_not_retrieved.csv` |
| Reports assessed for eligibility | retrieved reports with valid current final decisions |
| Reports excluded, with reasons | full-text exclusions by code, one reason per report |
| Studies included | full-text includes, after grouping companion reports into studies |

Records from registers, websites or citation searching have separate PRISMA boxes; add them by
hand. Check that the per-database numbers match what each database reported for the search; if an
export was capped or split, say so.

Both stages mark counts as provisional and withhold methods text while any required decision or
recheck is pending. Full-text completeness also includes unfinished title/abstract screening,
adjudication and QC. Every prepared record needs a final decision; the retrieved and not-retrieved
sets must cover exactly the current advances, with the title/abstract snapshot unchanged. A stale
set stays provisional until prepared and assessed again.

## 3. Methods text and AI disclosure

`*_methods_selection.md` is a draft with real numbers and `[TO COMPLETE]` slots. It covers what
PRISMA 2020 item 8 asks for: how many reviewers screened each record, whether they worked
independently, how disagreements were resolved, and which automation tools were used. The team
completes the dates of the runs, the human verification that actually happened (who checked what,
how many exclusions were sampled, what was changed), and the final human-confirmed numbers.

Never fill these slots with invented facts. If the team has not verified the decisions yet, the text
must not say it has. Check `model_labels` in the config: the text names the models from there, so
they must be the exact models that ran. Before submission, check the target journal's AI policy and
current guidance on AI in evidence synthesis (for example the RAISE recommendations), name the exact
models and the tool version, and keep the screening log as a supplementary file.

## 4. Reference-manager import

- **EndNote**: File > Import > File, "Reference Manager (RIS)", Unicode (UTF-8). The decision is in
  Label (`TA-Include`, `TA-Unclear`, `TA-Exclude-E3`), the reasons in Notes; build smart groups on
  Label. The record ID (`R00012`) is in the Reference ID field and in the note.
- **Zotero**: import each RIS file into its own collection; `--tag-keywords` adds the decision as a tag.
- **Rayyan or Covidence**: import the RIS files, or use the Excel log to compare decisions.

Each RIS record is the richest source version (PubMed first) of the de-duplicated group, with its
original fields untouched plus the label and note. Every rebuild writes all three category files,
including empty ones, so earlier group files cannot retain overridden records. Strings beginning
with formula or control prefixes are escaped as text in XLSX and CSV logs; the original record text
remains in the source data.

## 5. Hand-off to later skills

- **Corpus**: `*_literature_corpus.yaml` lists the advanced records (CSL-style authors, year, DOI or
  PubMed source pointer, venue, tags, `obtained_via: other`, `adapter_name: sr-screener`) with the
  decision in `tags` and `user_notes`. Give it to `literature-review-zh` (deep research mode), `paper-writer` or
  `survey-paper-writer` as the curated corpus; they read it first and search only for gaps. It has
  no abstracts, because abstracts can be publisher-copyrighted and the file is often shared.
- **Verification**: run `citation-checker` on the final reference list before submission.
- **Methods and results**: give the methods draft, the PRISMA counts and the excluded-with-reasons
  sheet to whoever writes the Methods, Results and flow diagram (`paper-writer` or
  `survey-paper-writer`).
- **What stays here**: screening decisions. The receiving skills read the corpus and do not
  re-screen it; a disagreement comes back here as an override with a reason.
- **Not covered**: data extraction from included studies, risk of bias and meta-analysis.
