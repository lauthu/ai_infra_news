---
id: "a9f4082dc016bed5c67ff634"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00103"
coverage: "paper"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "arXiv:2408.05235v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2408.05235v2"
sha256: "d48e171dad163bb1f0d2640dd2df5f52feea50d087e0d43367a89d3e4f385019"
pages: "15"
design_page: "8"
result_page: "11"
---

# throttLL'eM: Predictive GPU Throttling for Energy Efficient LLM Inference Serving

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00103) · [arXiv:2408.05235v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2408.05235v2)

## Bottleneck

During continuous generation, requests finish at different iterations while surviving sequences consume more cache blocks. Even at constant batch size, a GPU frequency that saves energy initially can later jeopardize token spacing and response deadlines.

## Mechanism

throttLL’eM tentatively adds each arrival to a scoreboard. Assuming one token per active request per iteration, it projects batch sizes and cache allocations through predicted completion times. A boosted decision tree estimates iteration throughput from these projections, engine size and frequency. The scheduler checks cache capacity, mean token spacing and completion deadlines at maximum frequency. After admission, the controller searches for the lowest feasible frequency across the instance. If generation exceeds its adjusted forecast, the scoreboard substitutes the model’s token limit. A separate controller periodically adjusts tensor parallelism using profiled load limits. [PDF page 8](https://arxiv.org/pdf/2408.05235v2#page=8)

## Reported evidence

Figure 10 evaluates Llama2-13B on an eight-A100 node using synthetic queries from an Azure trace scaled to 0.75–7.5 requests per second. Combining throttling and autoscaling reduced energy consumption versus four-GPU Triton by 43.8% with perfect predictions and 41.7% with simulated 30% prediction error at the 95th percentile. Full-trace 99th-percentile latency stayed below 31.3 seconds. [PDF page 11](https://arxiv.org/pdf/2408.05235v2#page=11)

## Limits

Sudden bursts caused temporary deadline violations while larger engines started. Simulated prediction errors may underrepresent systematic errors on real prompts.

## What to test

Do the energy savings survive live length prediction at matched first-token and tail latency during abrupt traffic increases?
