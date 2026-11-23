# De-templating and author voice

## Table of contents

1. Scope and order of work
2. Rubric: score each dimension 0 to 3
3. Macro argument
4. Paragraph organization
5. Syntax and rhythm
6. Vocabulary and stance
7. Citations and evidence
8. Abstract, introduction, conclusion
9. Keeping genuine contrast and uncertainty
10. Author voice and reader context
11. Final review questions

## 1. Scope and order of work

This reference covers structural de-templating and voice. The word-level lists
(typical AI-tone signals, the inflated-claim wordlist, the verb strength ladder)
already live in `paper-polish`; use those and do not copy them here.

Work in this order:

1. Read the whole editing unit (a passage, or the section plus the adjoining
   transitions in a long manuscript). Work out what each paragraph does and
   how claims, evidence, and qualifications connect.
2. Fix structure before vocabulary: empty framing, unsupported importance,
   repeated rhetorical contrasts, redundant closers, uniform paragraph shape.
3. Treat passive voice, formal words, punctuation, short sentences, and
   three-item lists as weak clues. Edit them only when context shows
   redundancy, hidden meaning, or an unwanted recurring pattern.
4. Compare the changed claims with the source, then review structural
   repetition that survived. Do another pass only to fix a named problem.
5. Run the content lock (`scripts/content_lock.py`) on the final text.

Style signals are not evidence of authorship. Never promise detector scores.

## 2. Rubric: score each dimension 0 to 3

- 0: no visible problem
- 1: local problem, understanding is not hurt
- 2: repeated, weakens the argument or the author's voice
- 3: systematic, needs restructuring

Do not add the scores into an "AI score". Fix level-3 problems first, then
level-2 problems that affect facts, evidence, or readability.

## 3. Macro argument

| Dimension | Symptom | Fix | Check |
|---|---|---|---|
| Clarity of the question | Grand background, real question appears late | Define object, scope, and the unresolved tension early | Can a reader restate the question in one sentence? |
| Specific contribution | "Fills a gap", "of great significance" | Name the new data, method, explanation, concept, or boundary condition | Can the contribution be compared item by item with prior work? |
| Chain of reasoning | Missing step between claim and conclusion | Add the step or weaken the conclusion | Is there enough support before each "therefore"? |
| Basis of choices | Many factors listed, no reason for the selection | Explain inclusion, exclusion, priority | Do theory, data, or task constraints support the choice? |
| Counterexamples and limits | Only forward arguments | Add real limits, exceptions, alternative explanations | Under what conditions does the conclusion fail? |

## 4. Paragraph organization

| Dimension | Symptom | Fix | Check |
|---|---|---|---|
| Paragraph task | Every paragraph is a general summary | Give each paragraph one rhetorical job | What does removing it lose? |
| Uniform length | Same sentence count and size | Split or merge by amount of evidence, not for variety | Is length explained by complexity? |
| Same openings | "Moreover", "At the same time", "Studies show" in a row | State the local claim or the real logical relation | Does the opening predict the paragraph's job? |
| Closing formula | Each paragraph ends with "of great significance" | Say how the evidence moves the argument | Does the ending give reasoning or only a verdict? |
| Mechanical symmetry | Every paragraph follows one three-step template | Allow definition, evidence, and counterexample paragraphs to differ | Do structural differences match differences in task? |
| Locked geometry | Most sections have the same paragraph count and sentences per paragraph | Split and merge by evidence unit; check the mode of paragraph counts | Why is the geometry identical when the functions differ? |
| Verdict endings | Every section ends with a boundary, recommendation, or "this section judges" | Use content-driven endings (mechanism, condition, contradiction) | Does the ending advance the topic or repeat a review comment? |

## 5. Syntax and rhythm

| Dimension | Symptom | Fix | Check |
|---|---|---|---|
| One sentence length | Most sentences similar | Short sentences carry conclusions, long ones carry relations | Does the variation do work? |
| Stacked clauses | that / which / whereas / while in a row | Split out the main judgment, keep necessary relations | Is the main clause easy to find? |
| Dense connectives | therefore / however / moreover in every sentence | Delete connectives implied by meaning | Is the logic still clear without them? |
| Formulaic punctuation | Repeated dashes, semicolons, parentheses | Choose by grammar and journal style | Does the mark signal insertion, coordination, or hierarchy? |
| Passive or actorless | Unclear who acted or decided | Name the actor where responsibility matters | Can the reader tell who did what? |
| Complexity mismatch | Simple facts written in a complex way, complex limits vague | Put complexity where the relation is complex | Does grammar match the concept? |

## 6. Vocabulary and stance

| Dimension | Symptom | Fix | Check |
|---|---|---|---|
| Stock phrases | "It is worth noting", "plays a pivotal role" repeated | Delete the lead-in, state the checkable content | Does the sentence lose information without it? |
| Empty evaluation | important, significant, comprehensive with no standard | Say the kind of importance, comparison, or evidence | Important to whom, on what scale? |
| Triad habit | Many exact A, B, C lists | Reorganize by the true number of categories | Does the triad come from theory or data, or from rhythm? |
| Synonym cycling | One concept under several names | Fix the term, vary ordinary words only | Could variation cause concept drift? |
| Overcertainty | clearly / proves / necessarily beyond evidence | Match the wording to the study design | Is an observational result written as causal? |
| Overvagueness | may / could so dense that nothing is judged | Keep necessary uncertainty and state its basis | Does each qualifier map to data, method, or politeness? |
| False authorial voice | "I think" with no analysis behind it | Show judgment through choice, comparison, interpretation | Does voice come from knowledge decisions, not pronouns? |
| Corrective negation saturation | Many "cannot / is not / rather than / does not" | Turn some into affirmative, scoped synthesis; keep necessary negation | Is the text explaining evidence or correcting a misreading nobody had? |
| Meta-judging voice | Repeated "the author's judgment", "central judgement", "bounded synthesis" | Give the comparison and the strongest inference directly | Is the basis still clear without announcing the judging? |

## 7. Citations and evidence

| Dimension | Symptom | Fix | Check |
|---|---|---|---|
| Decorative citation | Pile of references at sentence end | Say whether it supports, contradicts, extends, or is the method source | What does each citation do? |
| One paper, one sentence | Review summarizes author by author | Synthesize by problem, mechanism, method, dispute | Is there cross-paper comparison? |
| Evidence overreach | A local result written as general | Narrow the claim or add support | Do claim scope and source scope match? |
| Citation drift | Citation moved away from its claim after rewriting | Put it back by the closest checkable proposition | Can the reader tell which part it supports? |
| False precision | New percentages, years, sample sizes, page numbers | Delete details the source or manuscript does not verify | Is every precise item traceable? |

## 8. Abstract, introduction, conclusion

**Abstract.** Delete any era-setting background that fits any topic. Use the
fewest sentences for problem, method or material, main result, and
contribution. Result sentences give specifics, not "results are discussed".
Add no cause, generalization, or policy advice the body lacks.

**Introduction.** Do not force a fixed four-paragraph form. The gap must be an
arguable gap, conflict, or unresolved boundary, not just "little research".
Contributions match the later method and results one to one. Say why existing
explanations are insufficient before moving to the question.

**Conclusion.** Do not restate the abstract sentence by sentence. Answer the
research question first, then give the scope and remaining uncertainty. Outlook
follows from current limits or new findings, not a generic list. Do not mistake
smoother language for a theoretical contribution.

## 9. Keeping genuine contrast and uncertainty

An invented contrast makes an ordinary claim sound grand. Remove it when its
negative half adds no information. Keep contrasts between study groups,
competing mechanisms, measurement versus inference, or a stated misconception.
Keep negative results, exclusion criteria, and explicit limits on causal
reading. Keep `was associated with` when the design warrants it, and keep
meaningful `may`, `suggests`, `not`, and `only`. Rewriting a negative
statement positively is fine only when the same proposition and limits
survive. Definitions, summaries, and methodological repetition can stay when
they serve a reader.

Do not manufacture irregularity: vary structure because its information
requires it, and do not replace every section with a mechanism, limitation,
future-work template.

## 10. Author voice and reader context

**Using a sample.** Use whatever representative sample the user supplies; do not
require a fixed number of papers. Infer stable choices in terminology, reporting
verbs, argument progression, sentence rhythm, punctuation, and signposting.
Keep deliberate choices that fit the audience and format. A sample guides style;
it supplies no evidence for the new manuscript. Do not imitate sentence lengths
numerically, copy the sample's errors, transplant its claims, or invent an
opinion to create a personal voice. In academic prose, voice usually comes from
which evidence the author compares and how a relation is explained.

**Early text as a voice reference.** When the author's early writing (drafts,
transcripts of talks, a proposal) is available, read it beside the current text
and find where the original phrasing was plainer or more specific. Restore the
named actor and the concrete action where polishing replaced them with
abstractions.

**What the reader already knows.** A standalone manuscript must stand on its
own: keep background, definitions, design, and necessary summaries. An abstract
and a discussion may legitimately restate a result for different purposes. For a
cover letter, response to reviewers, or in-conversation explanation, use the
recipient's context and lead with the answer or the change. Every sentence
should have a reader function: defining, reporting, comparing, qualifying,
explaining, connecting, or summarizing. New information in every sentence is
not a requirement.

**Worked examples** (invented, for language only):

- Empty framing: "This finding is not merely an observation; it marks a pivotal
  step toward understanding the system." Edit to the specific supported finding
  in the paragraph. If none is supplied, do not make one up.
- Necessary negation: "The cross-sectional design does not establish whether
  poor sleep preceded itch." Keep the temporal and causal limit. A direct form:
  "The cross-sectional design leaves the temporal order of poor sleep and itch
  unresolved."
- Necessary parallelism: "We recorded temperature, pressure, and flow every 10
  seconds." Keep all three items and the interval; the count comes from the
  method.

## 11. Final review questions

1. Is any fact, source, or number present that the original did not have?
2. Did a correlation become causation, a possible become certain, or the scope
   widen?
3. Did a citation, negation, condition, comparative, or exception get lost
   when a sentence was split?
4. Was anything made "more human" by adding unnatural variation, errors, or
   irrelevant detail?
5. Do three paragraphs in a row still share sentence count, opening, and
   closing?
6. Were necessary field conventions kept, even where they look "too regular"?
7. Did the effort go into argument and evidence, not only word replacement?
8. Do most sections still share paragraph count, sentences per paragraph, or a
   verdict ending?
9. Are claim, boundary, and recommendation only reordered but still present in
   every section?
10. Is rigor shown by negation more than by stating what the evidence supports?
