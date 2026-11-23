# Revision rules: quick list and 66 patterns

## Table of contents

1. How to use the codes
2. Quick list (16 items)
3. Group 1: sentences (P1 to P13)
4. Group 2: words and terms (P14 to P24)
5. Group 3: conclusions, numbers, sources (P25 to P33)
6. Group 4: paragraphs and structure (P34 to P44)
7. Group 5: headings (P45 to P47)
8. Group 6: figures, tables, typography (P48 to P56)
9. Group 7: tone and style (P57 to P64)
10. Group 8: working methods (P65 to P66)
11. Worked examples

## 1. How to use the codes

The 66 rules come from more than 60 revision rounds on one English-language
dissertation. Each began as one sentence where a reader stopped, was written as
a checkable rule, and was then applied to the whole document. The codes are
stable: `scripts/flag_candidates.py` reports P8, P9, P34, P42, and P57 to P61,
marked with a gear below. Every other rule needs reading.

Numeric limits (paragraph length, type size, quote style) are defaults from one
dissertation. A venue template or style guide outranks them. Rules on typography
(P48 to P56) apply to documents you control, not to a publisher's camera-ready
layout.

## 2. Quick list (16 items)

After revising a passage, ask each question.

1. Would a first-time reader stop here? If yes, write down why.
2. One sentence reports one result.
3. A comparative (more, higher) says what it is compared with.
4. "Significant" belongs to a difference, an association, or a test, never to a
   share or a mean.
5. `this`, `these`, `the former`, `the name`: does the referent sit within the
   previous sentence?
6. One name per thing; plain words must not collide with defined terms.
7. A colon introduces a list, quotation, question, or definition.
8. Keep few "not A but B" set-ups; keep negations that carry content.
9. No em dashes joining clauses in running text.
10. Break runs of sentences with similar length or the same opening.
11. Delete empty transitions and summary endings, or replace them with content.
12. Use the author's and the field's words; prefer the common word.
13. The paper describes the study, not how the paper was written.
14. Research questions, quotations, numbers, and reflections are not edited by
    a model.
15. After each change, reread the paragraph and the one before; rerun the hard
    limits.
16. Check outside comments, from people and models, against the text first.

## 3. Group 1: sentences (P1 to P13)

| Code | Problem | Rule |
|---|---|---|
| P1 | A first-time reader must read it twice | Readable on first pass; for each double-read sentence name the cause (too long to hold, undefined word, referent not yet seen, garden path, unclear point, no link to the previous sentence) before editing; if no cause, do not edit |
| P2 | Two results in one sentence | One result per sentence; split `whereas` / `while` / `and` joins of two statistics |
| P3 | Nested clauses, or a second claim chained on | Split only when a long sentence (about 30+ words) chains a second claim; do not split for its own sake |
| P4 | Abstract subject or stacked nouns | Put the doer in the subject slot and the action in a verb; avoid noun stacks |
| P5 | Garden path | Add `that`, a preposition, or a verb so the structure is clear on first read |
| P6 | Pointer word far from its referent | Write the referent out when it is two sentences back or ambiguous |
| P7 | Reader does not know which noun | `the name` becomes `the interest's name`; say whose, which |
| P8 ⚙ | Comparative missing its other side | State what it is compared with |
| P9 ⚙ | Statistic word on the wrong object, or noun missing | Significance applies to differences, associations, tests; write "p value", not "below .05" alone; say whose percentage |
| P10 | Source or advice trailing after the clause | Give the source its own sentence or put it first |
| P11 | Quotation does not fit the sentence | Pronouns in the quote have referents; grammar fits; the description matches the quote |
| P12 | A word with a second reading, or colliding with a defined term | Pick a word with one reading |
| P13 | Evaluation word replaces the result | Say what was found, not "proved efficient"; say "enough for what" |

## 4. Group 2: words and terms (P14 to P24)

| Code | Problem | Rule |
|---|---|---|
| P14 | Two names for one thing | One concept, one name, in text, tables, and figures |
| P15 | One word with two meanings | One word, one meaning; ordinary words must not share a name with a construct |
| P16 | Data named by what was meant, not what arrived | Name data by what participants actually supplied |
| P17 | Sample participants mixed with generic roles | "participants" for the study; another word for the generic role |
| P18 | Coined or awkward labels | Use the field's existing word; coin only for a new construct |
| P19 | A word neither the author nor the field uses | Check exemplar papers and the cited literature first |
| P20 | Term used before defined; classic theory unexplained | Define at first use; describe a classic theory in a sentence on first use |
| P21 | Abbreviation or famous model not spelled out | Full name (and authors) at first mention |
| P22 | Borrowed technical word with a changed meaning | Use it only in its original sense |
| P23 | Name follows the construct, not the measurement | Name by what the scale measured; keep construct and measure apart |
| P24 | Rare word where a common one works | Replace it if the meaning is kept |

## 5. Group 3: conclusions, numbers, sources (P25 to P33)

| Code | Problem | Rule |
|---|---|---|
| P25 | Source does not support the sentence | Open the source and check every citation |
| P26 | Number cannot be reproduced, or contradicts another | Recompute from data and scripts; on a mismatch find where each came from before choosing; change numbers only with data support |
| P27 | Generalization wider, stronger, or weaker than the result | Claim exactly as far as the evidence goes, and claim fully what was done |
| P28 | Causal, non-significant, and mean wording off | No causal verbs for correlations; "not significantly associated", not "no relation"; write "on average" for group means |
| P29 | Counts presented as findings | Counts describe this sample; answer "what was said" in words first, counts later |
| P30 | An untested design stated as a premise | `should` appears only in recommendations drawn from results |
| P31 | Results appear too early | No results (or presupposed results) in the introduction, literature, framework, or method |
| P32 | Statistics term unexplained, or a qualifier with no precedent | Explain in plain words at first use; do not add qualifiers the literature does not use |
| P33 | Participant quotes differ from the transcript | Quote verbatim; mark omissions with ellipses; state the convention in the method |

## 6. Group 4: paragraphs and structure (P34 to P44)

| Code | Problem | Rule |
|---|---|---|
| P34 ⚙ | Two claims in one paragraph, or too long | One claim per paragraph; about 120 to 150 words, at most 180 (default, defer to the venue) |
| P35 | Built on later text | Use only what was already introduced |
| P36 | Paragraph opening does not connect to the previous paragraph | Pick up from the previous paragraph; connectives have referents |
| P37 | A reasoning step missing | Each sentence follows from the one before |
| P38 | Opening talks about the document, or starts with someone else's finding | Open with the topic; present this study before citing others |
| P39 | Same content in several places | One home per kind of content; report each result once and point back |
| P40 | Statements inconsistent, or an old statement left behind | When one place changes, find every sentence still written in the old state |
| P41 | Content that raises more questions than it is worth | Cut it or move it to the appendix unless a result or argument depends on it |
| P42 ⚙ | The paper narrates how it was written | No time-order of the work, comments about the writing, or pre-emptive answers to objections; no `now`, `originally`, `previously` |
| P43 | Method detail scattered | Say who and what tool once, in the method |
| P44 | Introduction does not step from gap to method | Each step follows from the last; results only as direction and meaning |

## 7. Group 5: headings (P45 to P47)

| Code | Problem | Rule |
|---|---|---|
| P45 | Heading reads as something else; colon sides do not connect; term too early | Ask the three heading questions; fix with the section's own words |
| P46 | Heading states a conclusion, a question, or the state of the analysis | Headings name content; sibling headings are parallel |
| P47 | Bold run-in heading is a fragment, awkward, or unclear | Write it as a complete, natural phrase |

## 8. Group 6: figures, tables, typography (P48 to P56)

| Code | Problem | Rule |
|---|---|---|
| P48 | Caption too long | Say what the figure shows; put the argument in the text |
| P49 | Axis choice ignores chart type | Bar charts start at zero; points and lines may be tightened; update the caption |
| P50 | Text in figures or tables too small | Not smaller than body text; do not shrink the figure |
| P51 | Bold in running text | Bold only for headings, run-in headings, list labels, and definitions of constructs |
| P52 | Italics for emphasis | Italics for terms and titles only |
| P53 | Quotes, punctuation, spelling inconsistent | Curly quotes, consistent punctuation placement, consistent names and compounds |
| P54 | Quotation lacks a location | Give a page or section for long sources or when the same source gives it elsewhere |
| P55 | Reference formatting errors | Protect acronyms and proper nouns; capitalize journal names |
| P56 | Words changed for layout | Solve layout by moving floats, never by changing words |

## 9. Group 7: tone and style (P57 to P64)

| Code | Problem | Rule |
|---|---|---|
| P57 ⚙ | Colon standing in for "because" or a full stop | Keep colons that introduce lists, quotations, questions, definitions |
| P58 ⚙ | "Not A but B" set-up | Say what it is; keep negations that carry content (limits, non-significant results, gaps). Change only a straw-man half, one that repeats the sentence, or one that repeats a nearby contrast |
| P59 ⚙ | Em dash | No em dashes joining clauses; also do not swap each for a colon or semicolon |
| P60 ⚙ | Sentences of equal length, or three in a row with one pattern | No five consecutive sentences within five words of each other; no three parallel items by habit; keep meaningful parallelism |
| P61 ⚙ | Hollow transitions and summary endings | Delete `Overall`, `In summary`, `It is worth noting that`, `Crucially`; replace a generic last sentence with content or cut it |
| P62 | Findings repeated nearby; mirror-image sentences | Say each finding once; avoid equation-like `the first...; the second...` sentences |
| P63 | Aphorisms, metaphors, gerund subjects, dramatic fragments | Say who did what, what was measured |
| P64 | Editing covers the author's voice | Keep the author's reasoning and named actors; do not let polish make a claim more certain than the original |

## 10. Group 8: working methods (P65 to P66)

| Code | Method | In one line |
|---|---|---|
| P65 | Revise a key passage that keeps changing | Through-line, read aloud as a stranger, eight checks, verify, place information, reread (see the reader-first method reference, section 5) |
| P66 | Turn an approved document into rules | Take the standards implicit in a document your advisor passed (proposal, published paper) and use them as rules on the new draft: define before use, build only on earlier text, claim only what the evidence supports, method before numbers, short captions, no templated endings, keep promises, no intensifiers, fair contrasts |

## 11. Worked examples

Taken from the dissertation the rules came from.

**P8, comparative needs its other side**

- before: also rated the content higher.
- after: also rated the content higher than the other participants did.

**P9, significance on the wrong object**

- before: the larger share of well-developed interests among posts was not
  significant
- after: Well-developed interests made up a larger share of those from posts
  than of those from browsing history, but that difference was not significant

**P28, the group mean and the non-significant result**

- before: was only weakly related to the count (rho = .34, p = .053)
- after: was not significantly related to the count (rho = .34, p = .053)

**P27, a generalization wider than the result**

- before: None of these works examines where the interest data come from.
- after: These studies do not compare alternative sources of interest
  information.

**P57, colon for a full stop**

- before: the channel was not a minor supplement: it provided
- after: the channel was not a minor supplement. It provided

**P58, rhetorical contrast**

- before: an interest is not one quantity but three
- after: an interest has three components

**P61, hollow transition**

- before: Together, the studies suggest three implications
- after: The studies suggest three implications

**P63, metaphor**

- before: interest acts as a bridge, making unfamiliar content reachable
- after: interest connects unfamiliar content to what the student already knows

**P64, abstract wording**

- before: This dissertation takes identification as its object.
- after: This dissertation examines how a tutor comes to know a student's
  interests.
