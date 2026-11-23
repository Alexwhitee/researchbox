# Method and Design: lead with the idea, then the mechanism

## Table of contents

1. Job of the section
2. The moves
3. Structure by paper type
4. Motivation for each module: four ways to write it
5. Equations
6. Figures and layout
7. Anti-patterns
8. Questions the section must answer
9. Self-check

## 1. Job of the section

The Method answers "how should the reader think about this?" before "how does it
work inside?". Lead with the abstraction, not the implementation. The abstraction
is the intellectual contribution; the implementation is the engineering
contribution. Reviewers often look at the pipeline figure first and read the text
second.

## 2. The moves

1. **Abstraction first.** Open with the mental model the reader should hold, named
   and defined, before any implementation detail. Test: does the section open with
   the core abstraction?
2. **Design justification (the "why" move).** For every major choice, say why it
   beats the alternatives. Often this is a short negative result: "the obvious
   approach fails because X", which makes the chosen design feel inevitable
   rather than arbitrary. Ground it in an observation or a requirement, not
   intuition alone.
3. **Component architecture.** Decompose into named stages or modules the reader
   can trace as a pipeline. Each name reflects its function and becomes the
   vocabulary the Experiments section uses. Overview figure first, then one
   subsection per component.
4. **The key knob.** Name the critical parameter or trade-off the user controls
   and show how it changes behavior. It demonstrates that the design is not
   one-size-fits-all.
5. **Robustness and edge cases.** Say what happens when assumptions fail (edge
   cases, sensitivity to key parameters, distribution shift). Its absence is a
   common reviewer concern.

**Overview paragraph** (4 elements): the setting (one or two sentences returning
to the problem definition), the core idea, a pointer to the pipeline figure, and a
roadmap of the subsections.

**Each module** carries a triple: its design (representation, structure, forward
flow from input to output), its motivation (which challenge from the Introduction
it addresses), and its advantage over the alternatives. Write the design first
(the skeleton), then add motivation and advantage. Each subsection should be
readable on its own.

## 3. Structure by paper type

Adapt the shape; the moves stay.

- **Technique / model**: Overview, then one subsection per module (motivation,
  design, forward process, advantage), then implementation details (or spread
  them at the end of each module).
- **Theory / algorithm**: Preliminaries (model, notation, known results), then Main
  Results with each theorem statement self-contained, a proof sketch giving the
  intuition for why it is true (full proofs in an appendix), and a discussion of
  tightness or whether conditions can be relaxed; then any algorithm the theory
  yields; then a light empirical check.
- **Benchmark / resource**: data collection (sources, scale, time range, ethics
  and licenses), annotation protocol (guidelines, annotator qualifications,
  agreement statistic, quality control), dataset statistics (with a comparison
  table against existing datasets), and the evaluation protocol (metrics, splits,
  recommended baselines, rules for a fair comparison). See also
  `tech-paper-template`.
- **Application-driven**: Problem formulation (translate the domain problem into
  an AI problem: inputs, outputs, constraints, objective), then domain-specific
  modules, each explaining why the domain needs it, plus deployment
  considerations. If the method is simple, do not pretend it is complex.

## 4. Motivation for each module: four ways to write it

| Style | Pattern | Use when |
|---|---|---|
| Problem-driven | "A remaining challenge is... To address this, we design..." | The module answers an explicit pain point from the Introduction |
| Observation-driven | "We observe that... Considering this, we introduce..." | The module comes from a finding in experiments or experience |
| Shortfall-driven | "However, the above design alone cannot... because..." | A second module covers what the first cannot |
| Opportunity-driven | "Benefiting from recent advances in..., we can..." | The module exploits a new tool or capability |

## 5. Equations

- Every equation has a job: it is referred to and explained in the text, or it is a
  key step of the algorithm. No decoration.
- Give the intuition first ("Intuitively, this means..."), then the formula.
- Keep the notation stable: one symbol per quantity, defined once, never reloaded.
- Never invent an equation. If a formal statement is needed and the author did not
  provide one, write the mechanism in prose and tell the author.
- Dense mathematics without a pipeline narrative is an anti-pattern: the math
  should survive but be subordinate to the flow.

## 6. Figures and layout

- The pipeline figure is the most important figure in the section. Data flow runs
  left to right or top to bottom; modules are visually distinct; key tensor shapes
  and the loss location are marked; training and inference paths are separated
  (for example dashed against solid). For figure design use `presentation-pipeline` (figure design mode); for
  the caption text see references/captions.md.
- **[AAAI-derived]** Plan the Method at roughly 1.5 to 2.5 pages and scale to the
  event's page limit. Algorithm pseudocode is often more compact than prose
  (`algorithm` with `algorithmic`; `algorithm2e` may conflict with the style).
  Float placement prefers top then bottom of the page, not piled at the end of the
  section. Do not shrink math below the minimum type size to gain space.

## 7. Anti-patterns

1. Opening with infrastructure ("Parsing the configuration file...") instead of
   the abstraction.
2. Formal math replacing intuition.
3. Presenting what (Abstract X, Concrete X) without why: add the justification.
4. Tutorial paragraphs for concepts the audience already knows.
5. Module names that are generic ("Module A") instead of names that reflect the
   function.
6. Unstable terms: the system or a module is called by different names in
   different places.

Headings test, for each subsection: a heading that names the topic ("System
architecture") is the minimum; one that argues for the design ("Why linear
approaches fail") is better; one that states the implication ("Partial failure
as a first-order requirement") is best.

## 8. Questions the section must answer

1. What is the core abstraction, in one named, defined sentence?
2. For each design choice: what was the alternative and why was it rejected?
3. What are the modules, how do they connect, and which Introduction challenge
   does each solve?
4. What is the one knob or trade-off the user controls?
5. What happens when the assumptions fail?
6. Can another team reproduce the work from this description plus the cited
   protocols? (Reproduction details may sit in Experiments or an appendix.)

## 9. Self-check

- Opens with the abstraction; overview has setting, idea, figure pointer, roadmap.
- Each module has motivation, design, forward process, advantage.
- Every Introduction contribution maps to a Method subsection.
- Equations each have a job and an intuition; symbols are stable.
- Pipeline figure is clear, with distinct modules and train/inference paths.
- Terms are defined at first use; the system name is consistent.
- No invented equations, details, or numbers.
- **[AAAI-derived]** Within the page budget; floats placed per the author kit.
