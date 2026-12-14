---
id: "51fc2a2e5ac83239ccd1f96d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.23919/ISC.2026.11520495"
coverage: "paper"
venue: "ISC High Performance"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "arXiv:2509.04827v3 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2509.04827v3"
sha256: "071a37e739f5902acf497974be22029cea2872eacdea91e4d4f2ea183d747d43"
pages: "19"
design_page: "6"
result_page: "18"
---

# VoltanaLLM: Energy-Efficient and SLO-Aware Disaggregated LLM Serving via Adaptive Frequency Control Íand State-Space Routing

[ISC High Performance 2026](https://doi.org/10.23919/ISC.2026.11520495) · [arXiv:2509.04827v3 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2509.04827v3)

## Bottleneck

Disaggregated inference must conserve energy while meeting separate first-token and inter-token deadlines. Prefill and decode respond differently to GPU frequency changes, and crossing a decode batch boundary can require an additional, mostly empty matrix multiplication tile.

## Mechanism

EcoPred learns latency from offline profiles and adapts online. At each frequency, it uses batched tokens for prefill and active requests plus cached tokens for decode. EcoFreq subtracts the longest queue wait from the prefill deadline and uses the inter-token budget directly for decode. Each iteration selects the lowest feasible frequency, defaulting to maximum when requests remain queued or no frequency qualifies. EcoRoute evaluates each possible decode placement. When only some placements require higher frequencies and the resulting spread stays within bounds, it chooses the lowest unchanged frequency. [PDF page 6](https://arxiv.org/pdf/2509.04827v3#page=6)

## Reported evidence

Table II reports a five-minute synthetic workload varying prefill and decode demand for LLaMA-3.1-8B on 80 GB A100s with two instances per phase. VoltanaLLM consumed 289,409 J versus 405,340 J for SGLang-1410. Attainment of the 600 ms first-token target fell from 97.85% to 96.05%, while attainment of the 60 ms inter-token target rose from 88.92% to 91.74%. [PDF page 18](https://arxiv.org/pdf/2509.04827v3#page=18)

## Limits

Persistent backlogs force maximum frequency, narrowing energy savings. The synthetic experiment does not isolate routing’s contribution.

## What to test

Near the 256-request batch boundary, does EcoRoute save energy over round-robin routing with identical frequency control and matched latency attainment?
