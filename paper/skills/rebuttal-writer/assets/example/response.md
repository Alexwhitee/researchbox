# Example response (synthetic; every fact below is invented for illustration)

We thank the reviewers for their feedback and appreciate the recognition of the clear problem setting.

**R1.W1 (missing baseline X).** We ran baseline X under the protocol of Sec. 5.1 on both datasets. It reaches 71.2 on Dataset-A against 73.4 for our method (log: runs/baseline_x.log). Table 3 in Sec. 5.2 of the revised paper includes this row. The comparison shows our method ahead on Dataset-A; it does not cover other datasets.

**R1.W2 and R3 (generality).** We agree the evidence covers two datasets (Table 2, Sec. 5.4). We will restate the claim in the abstract and Sec. 1 as applying to those settings.

**R2.Q1 (threshold).** The threshold is chosen on a validation split, as described in Sec. 3.2, paragraph 2. We will reword that paragraph so the selection procedure is stated first.

**R3.W3 (variance over seeds).** Repeated runs of the full training pipeline do not fit in the rebuttal window. The reported gains are 2.2 points on Dataset-A, so we limit our claim to the single-run comparison and mark this as a limitation.
