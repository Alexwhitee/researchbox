# Abstract: a miniature paper in five moves

## Table of contents

1. Job of the abstract
2. The five-move arc
3. Variants by paper type
4. Opening strategies
5. Planting something memorable
6. Closing
7. Hard rules
8. Hand-off to the Introduction
9. Questions the abstract must answer
10. Self-check

## 1. Job of the abstract

The abstract is the second thing a reviewer reads. It states, in one paragraph, the
problem, the gap, what was done, and what was found, in that order, so that a
reader who stops here still holds the paper's argument. Write it last, after the
Introduction and results are stable. Everything in it must also appear in the
paper.

## 2. The five-move arc

1. **Context**: the field or task and why it matters, in one sentence.
2. **Gap**: what existing approaches cannot do, with a consequence attached
   ("..., which leads to <specific cost>").
3. **Solution**: what this paper proposes or establishes; introduce the method name
   once here.
4. **Method**: the key mechanism, one or two sentences, with components that map
   to the gaps named in move 2.
5. **Results**: the strongest evidence (a number against a named competitor), or the
   finding and its significance.

Core links to check: each gap has a consequence; each method component answers a
gap; the length is short enough to read in half a minute.

## 3. Variants by paper type

| Type | Context | Gap | Solution | Method | Results |
|---|---|---|---|---|---|
| Technique / model | Task and importance | Existing method flaw | We propose NAME | Key mechanism | Hard number against the strongest baseline |
| Theory / algorithm (question to answer) | The model or setting in one sentence | What was already known to be hard or undecidable | The conclusion: what is shown | Proof strategy, with the intuition | The nature of the result and what it enables |
| Benchmark / resource | State of existing data or resources | Blind spots or biases in them | The resource built | Construction pipeline and evaluation protocol | Key findings and the value of the resource |
| Application-driven | The application scenario and its value (readable by an outsider) | The specific difficulty of applying AI in that domain | The AI solution for that domain | The core design and why it suits the domain | Domain effect and practical meaning |

## 4. Opening strategies

- **Define the task directly** (technique papers): "X has emerged as a mainstream
  approach for ...".
- **Scenario and pain in one sentence** (application papers).
- **Model, then the known difficulty** (theory papers): "X is a prominent model for
  ... A long line of work has shown that ... is undecidable."

## 5. Planting something memorable

| Device | Effect |
|---|---|
| A striking number | "from 12 hours to 10 minutes on one GPU" |
| A counterintuitive finding | "biases confound performance less than expected" |
| A minimal recipe | "compresses each feature into a single integer" |
| An inserted aside for the surprising part | Use sparingly, and avoid dashes where the venue or your reviser forbids them |
| "The first to..." | Only when it is true and supportable; otherwise omit |

Use at most one or two bold phrases in the whole abstract, and only where the
format permits them.

## 6. Closing

Do not end with "Code will be released". Better: the strongest result, a sentence
about significance ("These results show X can serve as a practical path toward Y"),
or, for theory, the open door the result creates.

## 7. Hard rules

- No citations inside the abstract (a named dataset or competing method is fine).
- No undefined acronyms; each name introduced here appears again in the paper.
- No superlatives you cannot back; no result the body does not report.
- Single paragraph; no new claim that the Introduction lacks.
- Define the method name once, then use the abbreviation.
- Check the venue's length limit and anonymity rules (for example, no identity hints
  or non-anonymous links when review is double-blind).
- **[AAAI-derived]** About 140 to 180 words in one paragraph; the award-paper mean
  was about 162 and the median about 168, and an upper limit near 200 to 220 words
  is the practical ceiling (the author kit sets no hard count). No `\cite` in the
  abstract; do not write "code will be released" with a link; the template's
  abstract environment handles paragraph formatting, so do not add manual breaks.

## 8. Hand-off to the Introduction

When the abstract is final, its sentences expand into the Introduction:

| Abstract sentence | Where it grows |
|---|---|
| Context | The first paragraph (background and running example) |
| Gap | The limitation paragraph, often reused with citations added |
| Solution | First sentence of the solution-overview paragraph |
| Method components | The body of the solution paragraph and the contribution bullets |
| Results | End of the overview paragraph and the last contribution |

This correspondence is a consistency constraint: the abstract and Introduction must
be answerable sentence by sentence. See `paper-writer` for the Introduction.

## 9. Questions the abstract must answer

1. What problem, and why does it matter?
2. Why do existing approaches fall short, and at what cost?
3. What does this paper do, in one sentence?
4. How, at the level of key mechanism?
5. What was found, with the strongest number or the finding itself?
6. Why should a reader care?

## 10. Self-check

- The five moves are present (or the right variant for the type).
- Every gap has a consequence; method components connect to the gaps.
- A memorable hook is present and honest; the ending is not boilerplate.
- No citations, no undefined acronyms, no unsupported superlatives.
- Facts match the Introduction and results exactly (numbers, names).
- Length is within the venue limit; no identity hints for blind review.
