---
id: "9f5534ad3ccc16c22da22faa"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi25/presentation/wang-zhuang"
coverage: "paper"
venue: "OSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "OSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi25-wang-zhuang.pdf"
sha256: "104e32231845710aaf3b873b61eefefb89e1b168f81b90a16837137bb93098d2"
pages: "21"
design_page: "9"
result_page: "13"
---

# ZEN: Empowering Distributed Training with Sparsity-driven Data Synchronization

[OSDI 2025](https://www.usenix.org/conference/osdi25/presentation/wang-zhuang) · [OSDI 2025 proceedings PDF](https://www.usenix.org/system/files/osdi25-wang-zhuang.pdf)

## Bottleneck

Sparse gradient synchronization can save network traffic in distributed training, but nonzero indices cluster unevenly and overlap differently across workers. Equal-sized tensor partitions overload individual aggregators, while increasing density after aggregation makes explicit indices expensive to transmit.

## Mechanism

Zen profiles early iterations to choose between hierarchical aggregation and balanced parallelism. In the latter, workers use a shared hash function to route every occurrence of an index to the same server. Independent secondary hashes locate storage within each partition. Threads retry collisions and use atomic writes to overflow storage when retries fail, preserving contributions without changing their destination. Servers aggregate matching indices and return bitmaps over their own precomputed index sets. Because these sets are disjoint, workers receive one bitmap bit per original parameter across all servers. [PDF page 9](https://www.usenix.org/system/files/osdi25-wang-zhuang.pdf#page=9)

## Reported evidence

Figure 11 reports LSTM training on One Billion Word with 16 machines, eight V100 GPUs each, 25 Gbps networking and batch size 128 per GPU. Zen achieved up to 1.67× the training throughput of SparCML, the strongest baseline, and 3.1× that of AllReduce. Figure 15 separately reports a 6.77× communication speedup over AllReduce. [PDF page 13](https://www.usenix.org/system/files/osdi25-wang-zhuang.pdf#page=13)

## Limits

For translation with batch size one and eight GPUs, the transfer-time model favors SparCML over balanced parallelism by 9%. That comparison excludes aggregation and encoding costs.

## What to test

If gradient overlap changes after profiling, how closely does Zen track the faster scheme’s measured iteration time?
