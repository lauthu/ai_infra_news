---
id: "1d179be692f8ad0777ffa9d2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/a46c84276e3a4249ab7dbf3e069baf7f-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication | Other Systems"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/a46c84276e3a4249ab7dbf3e069baf7f-Paper-Conference.pdf"
sha256: "2b31a4a1c5987bacc14c9a85c169d7a5700bb1277d0409c9f362ee3485d973af"
pages: "25"
design_page: "6"
result_page: "9"
---

# Mozart: Modularized and Efficient MoE Training on 3.5D Wafer-Scale Chiplet Architectures

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/a46c84276e3a4249ab7dbf3e069baf7f-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/a46c84276e3a4249ab7dbf3e069baf7f-Paper-Conference.pdf)

## Bottleneck

During mixture-of-experts instruction tuning, placing frequently co-activated experts together reduces duplicate token transfers but can concentrate work behind a shared memory interface. Four expert chiplets must serialize weight loads, while synchronous all-to-all dispatch adds another communication bottleneck.

## Mechanism

Mozart profiles routing decisions on the tuning dataset, clusters experts by co-activation frequency and assigns clusters to balance expected work across four switch groups. When several selected experts occupy one chiplet, a single token copy serves them all. Switches aggregate expert outputs locally. Within each group, the busiest cluster loads its weights during attention computation. Its subsequent execution overlaps loading the next cluster. Splitting tokens into microbatches also lets activation storage overlap computation. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/a46c84276e3a4249ab7dbf3e069baf7f-Paper-Conference.pdf#page=6)

## Reported evidence

Table 4 isolates the placement benefit on the simulated 1 GHz wafer with 16 expert chiplets. For Qwen3-30B-A3B-Base on Alpaca, Mozart-C averaged 5.77 dispatch copies per token versus 6.58 for Mozart-B. End-to-end step latency fell from 0.59 to 0.52 times the unoptimized baseline. The reported 1.92× overall speedup includes all three optimizations. [PDF page 9](https://papers.nips.cc/paper_files/paper/2025/file/a46c84276e3a4249ab7dbf3e069baf7f-Paper-Conference.pdf#page=9)

## Limits

Serialized weight loading remains the principal bottleneck and limits gains with slower storage. The evaluation uses one instruction dataset and provides no timings from fabricated hardware.

## What to test

With the Alpaca placement frozen, does Mozart-C retain its latency advantage over Mozart-B when a new instruction mix changes expert co-activation patterns?
