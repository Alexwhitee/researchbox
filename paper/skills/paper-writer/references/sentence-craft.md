# Sentence craft and the mechanical self-audit

## Table of contents

1. Ten quick fixes
2. Five principles
3. Sentence templates by job
4. Rhythm
5. Tense cheat sheet and common non-native patterns
6. Per-section sentence checks
7. Mechanical self-audit
8. What is intentionally not here

## 1. Ten quick fixes

After the draft is complete, search for these ten symptoms and fix each hit.

| # | Symptom | Problem | Fix |
|---|---|---|---|
| 1 | "novel" | Self-assessed novelty annoys reviewers | Delete; describe the concrete difference |
| 2 | "significantly" with no statistical test | Misused statistical term | "consistently outperforms" or a stated gain |
| 3 | "state-of-the-art" against old baselines | Overclaim | Name the strongest baseline and the margin |
| 4 | "better" with no comparator or size | Empty comparison | "outperforms [BASELINE] by [NUMBER] on [TASK]" |
| 5 | Three consecutive "is / are" sentences | Weak-verb pile-up | Use an action verb in at least one |
| 6 | "This is because..." | Ambiguous pronoun | Replace "This" with a noun phrase |
| 7 | Three sentences in a row starting with "We" | Monotonous rhythm | Change the second or third opening |
| 8 | "existing methods are limited" | Vague | Say which methods, under what condition, for what technical reason |
| 9 | "Extensive experiments demonstrate" | Filler | Replace with the actual numbers and datasets |
| 10 | Sentence ends on a weak word ("is used", "is shown") | Wasted end stress | Put the strongest information last |

## 2. Five principles

1. **Specific beats general.** Each time you write an abstract evaluation word
   (limited, powerful, effective, challenging), ask how, and by how much.
   "Existing methods are limited in handling large-scale data" becomes "While X
   reaches 82.3 percent on D, its throughput drops to 12 images per second above
   batch size 256." "Training is expensive" becomes "Training takes 8 GPUs for 72
   hours."
2. **Given before new.** Open a sentence with what the reader already knows and end
   with the new information. If the first five words do not tell the reader what
   the sentence is about, the link to the previous sentence is missing.
3. **One idea per sentence.** If "and" joins two independent points, split.
4. **Verbs drive the sentence.** Replace "X is a method for Y" with "X enables Y";
   "The results are shown in Table 1" with "Table 1 reports the results"; "has
   three components" with "integrates three components".
5. **End stress.** The end of an English sentence is where attention peaks. Put the
   figure or finding you want remembered there: "...surpassing the strongest
   baseline by 2.4 percent", not "...which is a significant improvement".

## 3. Sentence templates by job

Fill every slot from the author's own materials; never invent the content.

- **Opening**: define the task ("X has become a mainstream approach for..."), state
  a trend, state task importance, concede then turn ("Despite progress in..., ...").
- **Pain point**: technical limitation ("However, existing methods rely on..., which
  causes [specific cost]"), obstacle ("Despite..., [barrier] remains"), or a
  quantified pain.
- **We propose**: "We propose NAME, a [type] that [does what] by [mechanism]." Pick
  a verb that matches the claim: propose, introduce, present, establish (a theorem),
  construct (a dataset).
- **Method description**: enumerate components ("NAME consists of (i)..., (ii)...,
  (iii)..."); "By [gerund phrase], NAME [does what]"; mechanism then purpose;
  "Unlike X, which does Y, we do Z"; problem, observation, design.
- **Result**: number plus comparison ("NAME achieves X, outperforming BASELINE by
  Y"); observation plus interpretation ("We find that..."); ablation ("Removing C
  degrades M by D"); cross-benchmark summary ("consistent improvements across
  [range]"); significance closing ("These results suggest...").
- **Contrast**: "X focuses on A, while we address B"; trade-off statements; direct
  comparison.
- **Transition**: gap to solution ("[Gap summary]. To address this, we..."); method to
  experiments ("We evaluate NAME on... to answer..."); module to module ("However,
  A alone cannot..., because... We therefore introduce B"); paragraph to paragraph
  ("Building on [previous point], we next...").
- **Limitation**: "NAME has been tested only on [scope]; its applicability to
  [beyond] remains to be explored." / "Our analysis assumes [condition]; relaxing it
  is an open direction." / "[Dataset] covers [scope] but not yet [dimension]."

Verb strength for claims (weaker to stronger): suggests, indicates, shows,
demonstrates, proves. Use the strong end only for evidence that earns it
(`paper-polish` carries the full ladder).

## 4. Rhythm

- **Opening words**: three sentences opening with the same word read as monotone.
  Vary: "We" can become "Our method", "Specifically", or a direct subject.
- **Long and short**: short sentences (about 8 to 15 words) carry key claims; long
  ones (about 20 to 30) explain. Alternate. Split a sentence over about 35 words,
  unless it is one tight idea.
- **Pronoun distance**: resolve "this", "these", and "it" within the same or the
  immediately preceding sentence; otherwise use a noun.
- **Parallelism**: coordinate items in the same grammatical form: "improves
  accuracy, reduces latency, and shrinks memory footprint", not a third item with a
  different structure.

## 5. Tense cheat sheet and common non-native patterns

| Content | Tense | Example |
|---|---|---|
| What the method is | Present | "NAME consists of three modules." |
| What the experiments did | Past | "We evaluated NAME on five benchmarks." |
| What the results are | Present | "Table 1 reports the main results." |
| Prior work | Present perfect or past | "Prior work has focused on..." / "X et al. proposed..." |
| Outlook | Present or future | "Extending NAME to video remains future work." |

Frequent non-native patterns: "make an analysis on" (use the verb); "[method] can
[verb]" where the present tense will do; "according to our experiments" (use "Our
experiments show"); "in the following" (use "below" or a section reference);
"plays an important role" (say which role). Articles: no article before a method
name or first introduction ("We propose DropMessage."); "the" for a previously
mentioned specific thing; none for general plural nouns. For full Chinese-to-English
rewriting use `paper-polish`.

## 6. Per-section sentence checks

- **Abstract**: each sentence advances one move of the arc; every number carries its
  unit on first appearance; the method name appears early (by about the fourth
  sentence); the last sentence is not "code will be released".
- **Method**: each equation has a lead-in sentence and an interpretation sentence;
  each module subsection's first sentence says why the module is needed.
- **Experiments**: each result sentence has a number, a comparator, and a margin;
  "significant" appears only with a test; each ablation sentence names the removed
  component, the drop, and its size.
- **Conclusion**: wording differs from the abstract; limitations are specific; no
  new citation, figure, or number.

## 7. Mechanical self-audit

A search-and-inspect list for a final pass. Every hit is fixed or knowingly kept.
The typical AI-tone words, the inflated-claim list, and the hedge ladder live in
`paper-polish`; this list covers constructions that list does not. To confirm
nothing meaning-bearing changed during these edits, run `paper-polish`.

| Check | Find | Do |
|---|---|---|
| Content-free openers | "In this paper, we...", "In this section, we describe..." | Lead with the claim |
| Throat-clearing | Sentences starting "Moreover", "Furthermore", "Additionally", "Notably", "That said", "It is worth noting that" | Start with the claim; keep a connective only when a real logical move follows |
| Weak qualifiers | rather, very, pretty, quite, somewhat, fairly, certainly (as emphasis) | Delete or use a stronger word |
| Wordiness | "the fact that", "in order to", "the reason is because", "in terms of", "one of the most" | "that", "to", "because", direct phrasing |
| Coined forms | "thusly", "overly", "firstly / secondly", "-wise" | "first / second", plain words |
| Vague-mechanism hype | "unlocks", "is poised to", "opens the door to", "has the potential to", "keeps X from Y" | State the mechanism or the evidence |
| Figurative or showy verbs | "marshal", "orchestrate", "harness", "weave", "usher in", "delve into" | Use the plain verb unless it is precise domain jargon (amortize, traverse) |
| Decorative metaphor | "under the hood", "X meets Y" | Describe the mechanism |
| Rhetorical antithesis | "X, not Y", "not only X but also Y", "rather than" | Keep when the negation carries content; otherwise state the positive |
| Triads and parallel lists | Three-item lists of near-synonyms, or "X does A, B, and C" three times running | Keep only when the three items are distinct and load-bearing |
| Exclamation marks, stray rhetorical questions | "!" | Remove; at most one rhetorical question, in an Introduction |
| Precision pairs | affect / effect, imply / infer, fewer / less, "data is", "different than", "due to" | Check each hit for the wrong member |
| Dash and typography habits | Em dashes joining clauses | Use a comma, parentheses, or a full stop; many venues and advisors flag em dashes as machine-writing tells |
| Term drift | One concept under several surface forms; counts that disagree ("three stages" here, "four stages" there) | Fix one name per concept; reconcile counts |

Report counts per check, not "audited". Passive voice is not on this list on
purpose: a blanket ban is one lab's preference, and methods sections often need the
passive. Edit it only when it hides the actor.

## 8. What is intentionally not here

- Lab-specific voice rules and house macros (for example a ban on all passive voice
  or venue-specific paragraph macros): kept out because they are preferences of one
  group, not general guidance.
- Award-paper statistics and counts of how often a device appears: descriptive of
  one sample, so they are not used as rules.
- AI-tone vocabulary lists and the inflated-claim list: in `paper-polish`.
