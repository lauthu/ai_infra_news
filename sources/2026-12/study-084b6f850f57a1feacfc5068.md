---
id: "084b6f850f57a1feacfc5068"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3750499"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "Public repository copy"
evidence_url: "https://ennanzhai.github.io/pub/sigcomm25-syccl.pdf"
sha256: "b9ffd26585730cf230996de4bd3550c3772323e3fd94620d227e073d238e24c9"
pages: "18"
design_page: "9"
result_page: "12"
---

# SyCCL: Exploiting Symmetry for Efficient Collective Communication Scheduling

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3750499) · [Public repository copy](https://ennanzhai.github.io/pub/sigcomm25-syccl.pdf)

## Bottleneck

Fixed rings impose excessive hops on small collective messages and can leave bandwidth idle on large transfers. Jointly optimizing routes, transmission order and chunk sizes across a training cluster quickly overwhelms existing schedule synthesizers.

## Mechanism

SyCCL partitions communication into stages and groups of GPUs with equivalent connectivity. For AllGather, it searches for broadcast sketches from one source and remaps them to cover the remaining sources. It splits chunks across complementary sketches to match traffic to available bandwidth. Transfers competing within the same group and stage are optimized together. SyCCL solves each class of equivalent demands once and maps the solution to other groups. Its simulator allows a relay to forward a received chunk whenever its link becomes free, even before the preceding stage finishes. [PDF page 9](https://ennanzhai.github.io/pub/sigcomm25-syccl.pdf#page=9)

## Reported evidence

Table 6 reports GPT3-6.7B training with 16-way data parallelism at 630.0 ms per iteration with SyCCL, 653.0 ms with TECCL and 672.4 ms with NCCL, a 6.3% reduction versus NCCL. Section 7.1 calls the physical testbed A100 but lists A800 GPUs in each server. [PDF page 12](https://ennanzhai.github.io/pub/sigcomm25-syccl.pdf#page=12)

## Limits

Uneven expert traffic and degraded links undermine the symmetry required for efficient reuse. Early pruning can also discard faster schedules.

## What to test

How much training time does SyCCL save over NCCL when an interserver link degrades and schedule regeneration counts toward elapsed time?
