---
id: "9d65d9720c1d5c54da200ece"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol19/p1016-lu.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "PVLDB volume 19 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol19/p1016-lu.pdf"
sha256: "ff1b19c2c2f2373fc9bf378e344264d5adc700b5359a514d9ece1396c57f64c0"
pages: "16"
design_page: "6"
result_page: "10"
---

# RetroInfer: A Vector Storage Engine for Scalable Long-Context LLM Inference

[VLDB 2026](https://www.vldb.org/pvldb/vol19/p1016-lu.pdf) · [PVLDB volume 19 PDF](https://www.vldb.org/pvldb/vol19/p1016-lu.pdf)

## Bottleneck

Long-context decoding repeatedly scans a growing key-value cache, exhausting GPU memory and bandwidth. Offloading the cache to CPU memory introduces a PCIe bottleneck. Retrieving fewer tokens risks losing accuracy because attention sparsity varies across heads, queries and decoding steps.

## Mechanism

During prefill, RetroInfer clusters keys independently within 8K-token segments. The GPU retains centroids, cluster sizes and value sums while CPU memory holds the full key-value blocks. Each query ranks centroids by inner product. Initial and recent tokens receive exact attention alongside every token in selected clusters. For clusters assigned to estimation, a shared approximate weight lets the GPU use each cluster’s value sum without fetching individual vectors. A modified FlashAttention kernel merges the outputs. The buffer manager overlaps estimation with block lookup, retrieves cache misses over PCIe and updates replacement metadata asynchronously. [PDF page 6](https://www.vldb.org/pvldb/vol19/p1016-lu.pdf#page=6)

## Reported evidence

Figure 12(d) reports that on one 80 GB A100, Llama3-8B-1048K decoding throughput on the million-token needle-in-a-haystack workload reached 10.5× MagicPIG’s and 12.2× PQCache’s in tokens per second. Full attention exhausted GPU memory. The text does not specify a common batch size for those ratios. [PDF page 10](https://www.vldb.org/pvldb/vol19/p1016-lu.pdf#page=10)

## Limits

The centroid bound applies to unnormalized exponential sums. Task accuracy can still decline. At 128K context, this model recorded a 1.97% RULER accuracy drop against full attention.

## What to test

When generation repeatedly shifts between distant passages, does RetroInfer retain its throughput advantage at matched answer accuracy and tail latency?
