# Design and unit of analysis

## Table of contents

1. The three questions
2. Finding the independent unit
3. Units by research setting
4. Replication levels
5. Dependence structures and the matching analysis
6. Exclusions, missing data, blinding

## 1. The three questions

Before judging any number, answer in this order:

1. What was measured?
2. What unit was analysed (what is `n`)?
3. What inference is claimed from it?

Most statistical objections reduce to a mismatch between the second and the
third: the claim is about a population of independent units, the `n` counts
something that is not one.

## 2. Finding the independent unit

A unit is independent when knowing the result for one tells you nothing extra
about another beyond the treatment. Ask what would be resampled if the whole
study were repeated.

Warning signs that `n` is inflated:

- `n` equals the number of images, tokens, test items, cells, frames or
  measurements, but the experiment was run on one trained model, one animal,
  one patient, one culture or one batch.
- Several rows come from the same source (same patient, same document, same
  prompt template, same simulation seed) and are treated as separate.
- A reported `n` is much larger than the number of independent training runs
  or experimental repeats described in the methods.

When test items are the sampled population (for example benchmark questions
drawn from a task distribution), the items are the unit for inference about
that distribution, and the run-to-run variation of the system is a second,
separate source of uncertainty. Report which source the interval covers.

## 3. Units by research setting

| Setting | Typical independent unit | Not independent |
|---|---|---|
| Model training and evaluation | Independent training run (seed, data order, initialisation); for claims about task distribution, also the test items | Epoch checkpoints, evaluation of one run on many items reported as many runs |
| Benchmark comparison | Dataset or task for cross-benchmark claims; item for within-benchmark claims | Subscores of one benchmark counted as separate wins |
| Human evaluation | Rater and item, as crossed factors | Each rating as an independent datum |
| Simulation | Independent random-seed run | Time steps of one run |
| Animal or clinical | Animal, patient, donor, litter, cage, site (whichever the treatment was assigned to) | Cells, fields of view, repeated readings from one subject |
| Cell or wet-lab | Independent culture, preparation or experiment on different days | Wells, technical replicates, images |
| Survey and field | Respondent, cluster, plot, site | Repeated responses from one respondent |

If the treatment was assigned to a group (a class, a site, a cage), the group
is the unit, not its members.

## 4. Replication levels

Name the levels and say which one `n` counts.

- Technical replicates: the same unit measured again. They reduce measurement
  noise and do not add independent evidence.
- Biological or independent replicates: new units. These carry the inference.
- Repeated measures: the same unit across conditions or time. Analyse as
  such.
- Pseudo-replicates: sub-measurements reported as if they were independent.
  See `failure-modes.md`.

For ML, the equivalent ladder is: item-level noise, run-level noise (seed,
data order, augmentation), and setup-level variation (dataset, task, prompt).
State which of these the headline number averages over.

## 5. Dependence structures and the matching analysis

| Structure | What goes wrong if ignored | Analysis that matches |
|---|---|---|
| Paired or matched (same items scored by two systems) | Between-item variance swamps the difference; power is lost or p inflated depending on test | Paired test on per-item differences; paired bootstrap |
| Repeated measures over time or conditions | Correlation inflates evidence | Repeated-measures model or mixed model with the unit as a random effect |
| Nested (items within documents, runs within sites) | Effective sample size smaller than count | Mixed model or cluster-robust errors; aggregate to the cluster |
| Blocked or batched | Batch effects confound treatment | Include block; randomise within blocks |
| Time series, autocorrelated | Standard errors too small | Time-series methods; block bootstrap |

Name the model or test for each reported comparison; "significant" with no
test named is not a result.

## 6. Exclusions, missing data, blinding

Report, for every analysis: what was excluded, when the rule was set (before
or after seeing results), how many were removed per group, and whether the
conclusion holds with them included. For missing data, say how it was handled.
State randomisation and blinding when the design had them; if it did not, say
so rather than leaving the reader to guess. In ML, "excluded" includes runs
that diverged or crashed, which cannot be dropped silently.
