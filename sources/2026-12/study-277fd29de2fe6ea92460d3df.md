---
id: "277fd29de2fe6ea92460d3df"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790229"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | LLM Serving"
version: "arXiv:2511.07776v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2511.07776v2"
sha256: "4f82877a58a33f271318bbaca651094740ce554b266c4340d693d9e9be889919"
pages: "21"
design_page: "11"
result_page: "12"
---

# Streaming Tensor Programs: A Streaming Abstraction for Dynamic Parallelism

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790229) · [arXiv:2511.07776v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2511.07776v2)

## Bottleneck

Spatial dataflow accelerators struggle with uneven expert routing and variable attention lengths. Small static tiles repeatedly reload weights, large tiles waste on-chip memory through padding, and fixed request assignments leave parallel pipelines idle.

## Mechanism

STeP represents tensor dimensions symbolically and marks their boundaries with stop tokens. Explicit memory operators control buffering and off-chip transfers. Partition routes rows to experts, while Promote and Accum form tiles sized to actual expert demand and preserve empty streams. EagerMerge forwards available inputs through a shared compute region and identifies which expert weights to fetch. Attention requests initially follow round-robin assignment across four regions, then move to whichever region signals availability. [PDF page 11](https://arxiv.org/pdf/2511.07776v2#page=11)

## Reported evidence

Section 5.5 reports simulated end-to-end speedups of 1.27× for Mixtral-8x7B and 1.15× for Qwen3-30B-A3B against memory-matched static schedules expressible in Revet. Qwen also used 69% less on-chip memory and 54% fewer compute resources. The modeled accelerator provides 64 bytes per cycle per on-chip memory unit and 1,024 bytes per cycle off chip. [PDF page 12](https://arxiv.org/pdf/2511.07776v2#page=12)

## Limits

The introduction associates the larger speedup with Qwen, conflicting with Section 5.5. Simulator validation covers a SwiGLU layer with a congestion-free interconnect. Full-model silicon measurements are unavailable.

## What to test

Does Qwen retain its latency advantage when skewed expert routing causes scratchpad spills and competing transfers congest the physical interconnect?
