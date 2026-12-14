---
id: "79f516b4771af1ab5c2ff9cb"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00079"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172453134"
sha256: "8ccfb623ce92980582bed5c187b84fb54233da6de36612c9fb8a9ea6a9a57138"
pages: "1"
design_page: "1"
result_page: "1"
---

# SingularBit: Exploiting Synergy of Singular Value Decomposition and Low-Bit Quantization for Weight and KV Compression in LLM Inference

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00079) · [OpenAlex abstract](https://api.openalex.org/works/W7172453134)

## Bottleneck

Extended autoregressive decoding repeatedly reads model weights while the key-value cache grows. Compressing either source alone leaves substantial bandwidth demand from the other.

## Mechanism

SingularBit exploits rapid singular value decay in weights and attention distributions. It assigns weight precision offline according to singular value magnitude, then executes mixed-precision operations on a custom tensor core. During decoding, a separate compression engine adjusts cache precision using token importance and rank significance. [Abstract](https://api.openalex.org/works/W7172453134)

## Reported evidence

SingularBit compresses most weight parameters to 1–2 bits. The authors report synthesis in 28 nm CMOS and evaluation across language modeling, commonsense reasoning and long-context benchmarks. [Abstract](https://api.openalex.org/works/W7172453134)

## Limits

The abstract provides no cache compression ratio, accuracy change or speedup against a named baseline. Slowly decaying singular values could restrict compression opportunities.

## What to test

At matched long-context accuracy, how much bandwidth does joint compression save over weight-only quantization when attention singular values decay slowly?
