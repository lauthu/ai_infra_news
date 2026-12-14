---
id: "97808fdaf6ec97106ff59e9d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol20/p761-cheng.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2027"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | Other Systems | GPU Kernel"
version: "PVLDB volume 20 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol20/p761-cheng.pdf"
sha256: "f8b37f0642986aff5231f07e4b66dffb54f1f5116270e2a0af61d5d0f5171ac6"
pages: "9"
design_page: "7"
result_page: "7"
---

# MTServe: Efficient Serving for Generative Recommendation Models with Hierarchical Caches

[VLDB 2027](https://www.vldb.org/pvldb/vol20/p761-cheng.pdf) · [PVLDB volume 20 PDF](https://www.vldb.org/pvldb/vol20/p761-cheng.pdf)

## Bottleneck

Generative recommenders repeatedly process long histories that change little between visits but rarely share prefixes across users. Their combined cache exceeds GPU capacity, and restoring individual histories over PCIe leaves little opportunity to hide transfers during a short ranking pass.

## Mechanism

MTServe indexes 32-token GPU pages by user and appends only new interactions, excluding ranking candidates. A background stream gathers complete chunks for host storage. The manager caps pending transfers and skips users undergoing offload during eviction, allowing backed-up pages to be reclaimed through metadata updates alone. On a miss, two pinned buffers alternate between host preparation and transfer. Each layer waits for its own data and reads directly from the staging buffer while a separate kernel scatters that data into GPU pages. [PDF page 7](https://www.vldb.org/pvldb/vol20/p761-cheng.pdf#page=7)

## Reported evidence

Table 4 reports that on an NVIDIA A100 with 80 GB of memory, serving HSTU on KuaiRand-1K at batch size eight, MTServe reduced mean latency from 48.8 ms with the refined LMCache baseline B2 to 40.2 ms. The 99th percentile fell from 163.5 to 132.3 ms. [PDF page 7](https://www.vldb.org/pvldb/vol20/p761-cheng.pdf#page=7)

## Limits

On the separate 10,000-user production sample, total cache hits fell to 78.3%. Table 6 reports 99th-percentile latency of 316.1 ms against 320.4 ms for recomputation despite a 31% mean reduction.

## What to test

At fixed GPU capacity, how large can the active user population grow before rejected offloads erase the tail-latency advantage over recomputation?
