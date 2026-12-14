---
id: "871c5f25b687cecd93cf29a3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3689031.3696099"
coverage: "paper"
venue: "EuroSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "arXiv:2407.00088v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2407.00088v2"
sha256: "f1c2998bde40793dc599dad50c67e710272d4aab6290969424e1ce0c76343d47"
pages: "15"
design_page: "7"
result_page: "12"
---

# T-MAC: CPU Renaissance via Table Lookup for Low-Bit LLM Deployment on Edge

[EuroSys 2025](https://doi.org/10.1145/3689031.3696099) · [arXiv:2407.00088v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2407.00088v2)

## Bottleneck

During single-user decoding on edge CPUs, each generated token requires processing the model weights. Lower weight precision saves memory bandwidth, but unpacking and widening weights to match activations can consume those savings. Three-bit weights are especially costly because they cross byte boundaries.

## Mechanism

T-MAC decomposes weights into bit planes offline and arranges packed indices in tile traversal order. At inference, each group of four activations generates a table of 16 possible signed sums. Weight patterns select entries from registers, and multiple output channels reuse each table. Linearity allows the kernel to combine accumulated contributions using bit-position scales and a bias correction. Complementary patterns yield opposite sums, so storing half the table and negating entries recovers the remainder. For processors supporting only byte lookups, the kernel retrieves and recombines the two halves of 16-bit entries. [PDF page 7](https://arxiv.org/pdf/2407.00088v2#page=7)

## Reported evidence

Table 4 reports end-to-end generation for four-bit Llama-2-7B on a single Apple M2 Ultra CPU thread. Integrating T-MAC increased throughput from 5.65 tokens/s with llama.cpp to 7.34 tokens/s. Both achieved WikiText-2 perplexity of 5.96 and WinoGrande accuracy of 70.8%. [PDF page 12](https://arxiv.org/pdf/2407.00088v2#page=12)

## Limits

Optional fast aggregation reached 8.97 tokens/s but lowered WinoGrande accuracy to 67.8%. The table implies a three-percentage-point loss, inconsistent with the prose’s 0.3% figure.

## What to test

With fast aggregation disabled, how much throughput improvement survives long-context decoding once the target CPU saturates memory bandwidth?
