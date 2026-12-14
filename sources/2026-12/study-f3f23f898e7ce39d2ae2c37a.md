---
id: "f3f23f898e7ce39d2ae2c37a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00075"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172409985"
sha256: "05dcd02af8aa2ac20f886ce619b7a5a4abf4a97277ef2b09898e2a4da0da217c"
pages: "1"
design_page: "1"
result_page: "1"
---

# ConServe: Contiguity-Preserving Memory Management for Multi-Turn LLM Serving

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00075) · [OpenAlex abstract](https://api.openalex.org/works/W7172409985)

## Bottleneck

Multi-turn conversations repeatedly access growing KV caches. PagedAttention controls fragmentation but scatters virtual addresses, increasing translation overhead and requiring block table lookups.

## Mechanism

ConServe reserves a contiguous virtual address range for each conversation and maps physical pages on demand through CUDA virtual memory management. When the cache outgrows its reservation, lazy remapping resizes the range without copying cached data. Physical allocation can therefore remain flexible while virtual addresses stay contiguous. [Abstract](https://api.openalex.org/works/W7172409985)

## Reported evidence

Reported time-to-first-token reductions reach 74.4% against vLLM, 43.4% against vAttention-Turn and 19.1% against vAttention-Conv. Corresponding end-to-end throughput gains reach 35.1%, 15.6% and 12.1%. [Abstract](https://api.openalex.org/works/W7172409985)

## Limits

The abstract omits GPU models, conversation length distributions and individual remapping costs. Peak latency and throughput improvements need not coincide.

## What to test

When many conversations exhaust their reservations simultaneously, does ConServe still lower 99th-percentile time to first token compared with vAttention-Conv?
