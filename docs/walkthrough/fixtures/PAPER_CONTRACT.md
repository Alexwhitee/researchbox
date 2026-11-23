# PAPER_CONTRACT (synthetic example)

Synthetic: a made-up retrieval paper used only to exercise the bookkeeping.

## Claims

| id | statement | primary | minimum_convincing_evidence | anti_claim | where |
|---|---|---|---|---|---|
| C1 | Retriever R reaches higher exact match than baseline B on benchmark W | true | 3 seeds, same index and budget | the gain comes only from a larger index | Sec 4.1 |
| C2 | R answers faster than B in every deployment setting | false | latency in all three settings A, B, C | caching differences between the systems | Sec 4.2 |
| C3 | R transfers to a second corpus without retraining | false | exact match on corpus V with a frozen R | V overlaps the training data | Sec 4.3 |
