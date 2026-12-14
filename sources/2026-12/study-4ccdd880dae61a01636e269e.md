---
id: "4ccdd880dae61a01636e269e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3676642.3736114"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "arXiv:2410.19274v3, title variant with the same ASPLOS DOI printed on the first page"
evidence_url: "https://arxiv.org/pdf/2410.19274v3"
sha256: "eb2113b8bc1f3746d1d67caabf4c46529e60909da9415eeed429952e72093807"
pages: "16"
design_page: "7"
result_page: "13"
---

# Neuralink: Fast on-Device LLM Inference with Neuron Co-Activation Linking

[ASPLOS 2025](https://doi.org/10.1145/3676642.3736114) · [arXiv:2410.19274v3, title variant with the same ASPLOS DOI printed on the first page](https://arxiv.org/pdf/2410.19274v3)

## Bottleneck

Smartphones can accommodate larger language models by fetching only active feed-forward neurons from flash. Scattered activations generate small reads that exhaust the storage command queue before using available bandwidth. Fetching fewer bytes can consequently increase inference latency.

## Mechanism

Neuralink profiles pairwise neuron co-activation offline and assigns shorter graph edges to pairs that activate together more often. It greedily joins the closest endpoints of distinct chains, rejecting connections that would create cycles or give a neuron more than two neighbors. The resulting path determines flash placement. At runtime, the system merges nearby reads by fetching intervening inactive neurons when the gap is sufficiently small. It disables merging when storage bandwidth saturates. Cache admission favors isolated neurons because caching part of a contiguous segment can fragment subsequent flash reads. [PDF page 7](https://arxiv.org/pdf/2410.19274v3#page=7)

## Reported evidence

Table 8 reports 802.01 ms per token for 16-bit OPT-6.7B on a OnePlus 12 with OpenWebText for both profiling and testing, a 1.67× speedup over LLMFlash. Profiling on WikiText raised latency on the same OpenWebText test to 1031.41 ms per token and reduced the speedup to 1.30×. [PDF page 13](https://arxiv.org/pdf/2410.19274v3#page=13)

## Limits

The offline layout remains sensitive to workload changes. The authors reimplemented LLMFlash in llama.cpp because its original implementation was unavailable. Table 8 omits absolute baseline latencies.

## What to test

Does a single fixed layout retain its latency advantage over LLMFlash when alternating between instruction, mathematics and web-text requests at the same cache capacity?
