# Rhythm pass

## Table of contents

1. When to run it
2. What the report flags
3. Moves that improve rhythm
4. Fillers and stock transitions
5. Constraints
6. Section checklist

## When to run it

After the draft is complete and the claims are settled. Not during drafting,
not for citation work, not for structural LaTeX fixes. It is a read-aloud
polish for text that already says the right things.

## 2. What the report flags

`scripts/prose_rhythm.py` removes math, floats and comments, then reports:
runs of three sentences of similar length (within 25 percent), sentences over
40 words, a list of filler phrases, a count of stock transitions at sentence
start, and the spread of paragraph lengths. These are candidates, not verdicts.
A deliberate parallel structure can stay.

## 3. Moves that improve rhythm

- Mix sentence length: short (5 to 12 words), medium (13 to 22), long (23 to 35). Avoid three similar lengths in a row.
- Vary paragraph size: 2 to 3 sentences for emphasis or a turn, 4 to 5 for standard exposition, 6 to 8 for a complex argument. One main idea per paragraph, stated early.
- Break a long chain of subordinate clauses; merge choppy fragments that share a subject.
- Prefer active voice and concrete verbs over "shows", "does", "works".
- Replace hedge stacks ("may potentially") with a single qualifier that matches the evidence.
- Avoid the same opening word across adjacent sentences ("This", "In practice").
- Use semicolons sparingly, about one per paragraph at most.
- Make sure every figure and table is referenced and explained in the text.

## 4. Fillers and stock transitions

| Replace | With |
|---|---|
| in order to | to |
| due to the fact that | because |
| in the context of | in, for |
| a large number of | many |
| in spite of the fact that | although |
| at the present time | now, currently |
| for the purpose of | to, for |
| it is worth noting that | delete, or state the point directly |

Drop "However," "Therefore," "Moreover," "Furthermore," "As mentioned above,"
when the paragraph structure already carries the relation. Keep a connective
that marks a real contrast or consequence the reader would otherwise miss.

## 5. Constraints

- Citation count and attachment unchanged.
- No change to technical claims, data or terminology; do not expand abbreviations.
- No change to LaTeX commands, environments, captions, or figure and table references.
- No em-dashes introduced.
- Meaning-affecting rewording, such as softening or strengthening a claim, is
  not a rhythm edit. Flag it and hand it to `paper-polish`.

## 6. Section checklist

- [ ] `verify_edit.py` reports no protected change.
- [ ] No run of three similar-length sentences remains without reason.
- [ ] Paragraph lengths vary.
- [ ] Filler phrases and stock transitions removed where redundant.
- [ ] Each citation still supports the claim it sat beside.
- [ ] Build is clean after the edit.
