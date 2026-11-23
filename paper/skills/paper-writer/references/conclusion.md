# Conclusion and Limitations

## Table of contents

1. Job of the conclusion
2. Three-part structure
3. Faults to remove
4. Rewrites
5. Adjustments by paper type
6. Questions the conclusion must answer
7. Self-check

## 1. Job of the conclusion

The conclusion is the last section a reviewer reads; the aim is that they close the
PDF with a clear picture. It is not a second Introduction and not an abbreviated
Discussion. The abstract previews, the Introduction expands, and the conclusion
looks back. It introduces no new experiments, concepts, or citations. Keep any
claim within what the results support (`paper-writer` governs claim strength).

## 2. Three-part structure

**Part 1, summary (2 to 3 sentences).** Restate the contribution in different words
than the abstract and Introduction: what was done, by what core mechanism, and the
one most important result against the strongest competitor. Gather the contribution
list into one synthesis, not a bullet-by-bullet recap.

**Part 2, limitations and discussion (2 to 4 sentences).** Be specific about where
the method may not work, which data types were not tested, the compute or deployment
cost, and the gap between assumptions and practice. A limitation that names the
model, the setting, or the condition tells the reader exactly how far the claim
reaches. Example shape: "our adapter currently supports only X; extending to Y
requires Z, which we leave to future work".

**Part 3, future work (1 to 2 sentences).** Specific, with a reason: "Extending
NAME to [setting] is a natural next step, since [limitation] could be handled by
[approach]." Each direction should follow from a limit or a finding of this paper.

## 3. Faults to remove

| Fault | Problem | Fix |
|---|---|---|
| Recap of each contribution ("we proposed... we also introduced... we further...") | Reads like the contribution list pasted in | One synthesizing sentence plus one result sentence |
| "Future work could explore many directions" | No information | One or two concrete directions |
| No limitations | Looks as if the authors did not think critically | At least one or two specific limitations |
| Marketing tone ("first to", "significantly advancing the state of the art") | A conclusion is not an advertisement | State the finding as a checkable insight |
| New figure, table, or citation | Conclusion adds nothing new | Move it to Experiments |
| Too long | Takes space from the body | Two or three paragraphs |
| "Code will be released" | No information; may break blind review | Delete |
| Repeats the abstract | Redundant | Rewrite in different words, add the boundary |

## 4. Rewrites

**Recap to synthesis**

- Before: "We proposed FlowRefine, a flow-based refinement module. We also introduced
  a temporal consistency loss. We further designed a multi-scale fusion strategy.
  Experiments on three datasets show our method outperforms existing approaches."
- After: "We presented FlowRefine, which unifies flow-based refinement, temporal
  consistency regularization, and multi-scale fusion in one end-to-end frame
  interpolation framework. Across three benchmarks spanning synthetic, real, and
  high-resolution settings, it improves on prior work (2.1 dB on one, 1.8 dB on
  another)."

**Generic to specific future work**

- Before: "Future work could explore many directions, including better
  architectures, more data, and different domains."
- After: "A natural next step is the multi-frame setting, where the consistency loss
  could use longer-range motion. The model is trained only on synthetic triplets;
  self-supervision on real video pairs could narrow the domain gap."

**Boast to limitation**

- Before: "Our method achieves state-of-the-art results across all benchmarks,
  demonstrating its effectiveness and generalizability."
- After: "FlowRefine performs well on the standard benchmarks, with two limits. All
  evaluated clips are under ten seconds, so long video with scene changes remains
  untested. Multi-scale fusion adds about 15 percent parameters over a single-scale
  baseline, an accuracy-efficiency trade-off future work could reduce."

(The examples are illustrative, with invented numbers; never copy a number into a
real paper.)

## 5. Adjustments by paper type

| Type | Limitations focus | Future work focus |
|---|---|---|
| Theory / algorithm | Assumptions, whether conditions can be relaxed | Open problems, relaxed conditions |
| Technique / model | Compute cost, data types not validated | New domains or tasks |
| Benchmark / resource | Coverage limits, annotation bias | How the community should use and extend it |
| Application-driven | Failure modes in real deployment | Larger deployment, long-term effect |

## 6. Questions the conclusion must answer

1. What is the core contribution, in words different from the abstract?
2. What is the decisive result, and against whom?
3. Within what boundary does the claim hold, and what does it not establish?
4. What follows next, and why does it follow from this paper?
5. Could someone who read only the abstract and the conclusion say what was done?

## 7. Self-check

- Two or three paragraphs, with summary, limitations, and future work.
- The summary uses wording different from the abstract and Introduction.
- Limitations are specific (setting, model, condition), not generic.
- Future work is concrete and follows from the limits.
- No new figure, table, citation, claim, or marketing words.
- No "code will be released" in blind-review submissions.
- **[AAAI-derived]** At most about half a page; placed after the main text and any
  appendix, ethics statement, or acknowledgments and before the references (check
  the current author kit for the exact order); same type size as the body.
