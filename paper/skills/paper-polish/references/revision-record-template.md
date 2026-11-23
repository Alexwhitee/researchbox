# Revision record template

Use this when the author asked for a record, when the revision was large, or
when anything needs the author's decision. For a short edit, return the text and
a two-line note instead.

Apply changes in place only when the user asked for edits. Otherwise propose
them as exact old text and new text.

## Template

```markdown
# Revision record: <document or section>

## 1. Scope and frame
- Language and venue or audience:
- Sections covered (and sections not read):
- Frozen content (reported, not edited):
- Hard limits (word cap, page count) and their status after the edit:
- Voice sample used: yes / no

## 2. Content lock
Command and status: `python scripts/content_lock.py original revised` -> PASS / REVIEW / FAIL

| Category | Difference | Decision |
|---|---|---|
| Numbers | `23.4%` -> `24.3%` | reverted / confirmed by author / needs confirmation |
| Citations | `lee2021` removed | restored |
| Hedges / boosters | `suggests` -> `shows` | softened back / needs confirmation |

Semantic review done on changed sentences: yes / no. Items that need the
author: listed in section 6.

## 3. Reader stops fixed
Document order. One row each.

| Where | Rule | Original (exact) | Why a reader stops | Fix |
|---|---|---|---|---|
| Sec. 2, para 3 | P8 | ... | comparative has no second side | ... |

## 4. Flags read and left alone
Grouped by code, with the reason (for example, "P58: negation carries a
limitation; kept").

## 5. Frozen content with a problem
Reported without a fix. Quote the text and say what the problem is.

## 6. Needs the author's decision
- Edits that may touch meaning (before / after / risk).
- Places where an argument or evidence seems missing (not invented).
- Numbers that could not be reproduced here.

## 7. Counts
By rule code, and which parts were read versus not read.
```

## Rules for the record

- Quote sentences exactly. Give the location (section, paragraph, or source
  line).
- Say plainly which parts were not read. Never imply a full pass when parts were
  skipped.
- State the outcome of every check that was run, including failures.
- Do not include an "AI score" or a detector estimate.
- A clean copy goes in a separate file or message from this record.
