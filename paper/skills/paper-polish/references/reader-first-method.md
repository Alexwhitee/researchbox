# Reader-first revision method

## Table of contents

1. Ground rules
2. One case, one rule, the whole document
3. Three ways to sweep a document
4. Reading protocols
5. A passage that keeps being rewritten
6. Frozen content
7. Processing outside reviews
8. What to record

## 1. Ground rules

1. **Read first, then verify.** A script lists candidates. Each decision needs a
   reading of the sentence in context. Never apply a pattern mechanically.
2. **Keep the author's voice.** Use plain words and the words of the field. Add
   no new claims, numbers, or citations. Keep the author's reasoning and the
   actors the author named.
3. **Leave frozen content alone** (section 6).
4. **One case, one rule, the whole document** (section 2).
5. **Each fix can create the next problem.** After every change, reread the
   paragraph and the one before it, and rerun the hard limits (word caps,
   paragraph length, page count).
6. **Check outside reviews before applying them** (section 7).
7. **Keep records** (section 8).

## 2. One case, one rule, the whole document

Every round has four steps:

1. **One concrete case.** A sentence where a reader stopped: the author while
   reading aloud, an advisor, a friend, or a reviewing model.
2. **Fix that place.**
3. **Name the class.** Write the problem as a rule that can be checked. Make it
   abstract enough to check and not so abstract that it merges two different
   things. If an advisor points at "the revision history of the research
   question", searching only for those words finds one place; searching by the
   reader's logic (sentences that tell the order of the work, comment on how the
   paper is written, or answer an objection nobody raised) finds three kinds.
   Too broad is also an error: renaming every "route" to "data source" gives two
   different things one name.
4. **Check the whole document with the rule.** Read sentence by sentence, mark
   suspects, verify each, fix, and record.

## 3. Three ways to sweep a document

1. **Read every sentence.** Slowest, but finds stops no script knows.
2. **Script for candidates, then read each in context.** `scripts/flag_candidates.py`
   lists places by word or sentence pattern; judgment stays with the reader.
3. **A reader with no background.** Ask a person or model that has not seen the
   paper to report only where it is unclear or needs two reads, then check each
   report against the text before applying it.

Prompt for a reader with no background (first round):

```text
You are reading my manuscript for the first time. Do not rewrite it.
List every sentence where a careful first-time reader would stop or read twice.
For each: the page, the exact sentence, why a reader stops (one clause),
and the smallest fix in my plain style (no new claims, numbers or citations;
no em dashes). Do not comment on research questions, quotations or numbers;
report problems in them without proposing a rewrite.
```

Second round: give the reviewer the list of what changed (before, after,
location) and ask it to look only at whether the new changes created problems,
then to read the chapters it skimmed the first time.

## 4. Reading protocols

### 4.1 First-time reader (full text)

Read in order, once, without the change log. Prefer the PDF; some problems
(quote glyphs, small type) show only there. For every sentence ask:

1. Do I have to read it twice? If yes, name the reason in a phrase: a pronoun
   with two possible referents; a clause that turns the sentence late; a noun
   used as a verb; a technical term where a plain word would do; a colon or
   semicolon where a full stop belongs; a word a native reader would not use.
2. Does it look right on the page (quotes, dashes, spacing before citations,
   a page or section locator on direct quotations)?
3. Do names and terms match each other and the reference list, with one
   spelling per term?
4. What is the punctuation habit? Count colons, semicolons, and parentheses per
   chapter. Colons that introduce a list, quotation, question, or definition are
   fine; colons that stand in for "because", "that is", "by", or a full stop
   should be few.
5. Any typo, repeated word, missing article, wrong preposition, or
   subject-verb mismatch? List each.
6. Would a committee member ask what this sentence means (an undefined
   abbreviation, a word with a special meaning used without notice)?

Do not skip a paragraph because it looks fine. Report in page order: page,
exact sentence, why the reader stops, a fix in the author's plain voice.
Frozen content is reported without a fix. End with the punctuation counts per
chapter and which chapters were read.

### 4.2 Headings

For each heading, in order:

1. Read it in the table of contents as someone who has not read the section and
   say what you think the section does.
2. Read the first paragraph and the roadmap sentence that introduces the
   section, and note what it actually does, in the paper's own words.
3. Ask three questions: Can it be read as something else out of context (a
   metaphor with a second natural reading, a pronoun with two referents, a
   definite noun with no referent, a word that collides with a core verb or a
   defined term, a normative section titled like a finding)? Do the two sides of
   a colon connect (Y answers X, Y is X, or Y lists X's parts)? Is every term
   used too early or too loosely?

Do not flag a heading that is general but accurate ("Method", "Data and
Transcripts"). When a heading changes, change every sentence that refers to the
section by its old name. Prefer the paper's own words and plain nouns over
metaphors.

### 4.3 Reading aloud

Read one section at a time and record. Stop wherever you stumble and say why on
the spot. Transcribe, treat each stop as a case, and process it with the loop
in section 2. The author's own spoken reason is the best source for the rule.

## 5. A passage that keeps being rewritten

For an abstract, the first section of an introduction, or a conclusion that has
been revised many times:

1. **Write the through-line**: one or two sentences saying what the whole paper
   is about. Cut or move any sentence that serves no part of it.
2. **Read it as a stranger**, sentence by sentence: whose, who did it, how, why
   here, what does this word mean here?
3. **Eight checks.** (a) Say who did what to whom, and how, before giving a
   result; a number with no frame gets a frame or goes. (b) Put the core
   construct first and use its name after defining it; state the key result the
   through-line depends on. (c) One scope per statement: do not mix mean and
   median, one answer and a whole session, others' findings and your own, two
   chosen results and all results. (d) Name things by what was measured, with
   words that cover every case. (e) Economy: move what does not serve the
   through-line to the section where it belongs, instead of deleting it.
   (f) Exact verbs, no awkward subjects, no verbless sentences, parallel
   coordination. (g) Find the sentence a sharp reader would challenge and check
   it against the data; do not overclaim; keep the conditions the conclusion
   depends on; write untested ideas as possibilities. (h) Close the loops:
   whatever the opening introduces is unpacked, answered with results, and
   echoed at the end.
4. **Keep only what you have verified**: recompute every number or find it in
   the section that reports it; find the supporting sentence for every claim.
5. **Each kind of information in its place**: through-line in abstract and
   conclusion, procedure in methods, scoped numbers in results, interpretation
   in discussion, unproven things in limitations, full detail in the appendix,
   and revision history only in the log.
6. **Reread the passage and the one before it.**

## 6. Frozen content

List these every round and report problems without proposing a rewrite unless
the author asks:

- the wording of research questions;
- quotations, from the literature and from participants;
- numbers, unless the data support the change;
- the author's own reflections;
- anything the author has already decided.

## 7. Processing outside reviews

- **Check, then adopt.** Compare each point with the text and the data. Adopt
  what holds, adjust what holds in part, and give a reason for what does not.
  Typical failures of outside review: a model misreading a table column, or a
  suggested sentence split that drops a qualifier such as "as an untested
  hypothesis".
- **Do not reopen a closed point.** Give the next reviewer the list of points
  already checked and decided, and ask it not to raise them again without new
  evidence.
- **Give the second round a new task** (section 3).

## 8. What to record

For each change keep: the exact old text (it must occur once in the file), the
new text, a backup of the file, and a log line saying why, ideally in the
words of whoever raised the issue. Also keep the results of the compile and
the hard-limit checks (page count, table-of-contents pages, citations,
paragraph length, and the counts for the rules this round touched). With these
records a large sweep is safe, and any single change can be undone.
