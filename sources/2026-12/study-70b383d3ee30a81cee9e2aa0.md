---
id: "70b383d3ee30a81cee9e2aa0"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=ubIvpetAd6"
coverage: "paper"
venue: "MLSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "MLSys 2025 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2025/file/bc82dbfbfa43232be85b8d9838f49c3e-Paper-Conference.pdf"
sha256: "2201b1ef2609311ac2f5ee571a63653c2190d8a2bbe241c0c132cbcae5288383"
pages: "13"
design_page: "7"
result_page: "10"
---

# SOLA: Optimizing SLO Attainment for Large Language Model Serving with State-Aware Scheduling

[MLSys 2025](https://openreview.net/forum?id=ubIvpetAd6) · [MLSys 2025 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2025/file/bc82dbfbfa43232be85b8d9838f49c3e-Paper-Conference.pdf)

## Bottleneck

When prefill and decoding share GPUs, prioritizing incoming prompts delays ongoing generation, while uninterrupted decoding increases first-token latency. Fixed scheduling rules leave some requests with unused latency budgets as others miss their deadlines.

## Mechanism

After each iteration, SOLA computes the worst observed first-token and average output-token latencies relative to their respective targets. It compares these ratios over a sliding window and prioritizes the phase with the higher ratio while constraining the other, following Table 2 on page 7. Within each phase, it ranks requests by predicted latency, estimating remaining generation length from completed requests. Prefill priority limits prompt tokens to protect decoding. Decode priority admits enough waiting prompts to protect first-token deadlines. A peak memory estimate screens requests for future cache allocation failures. If both latency targets are exceeded, SOLA relaxes the maximum-based constraint to a percentile so scheduling can continue. [PDF page 7](https://proceedings.mlsys.org/paper_files/paper/2025/file/bc82dbfbfa43232be85b8d9838f49c3e-Paper-Conference.pdf#page=7)

## Reported evidence

Section 6.3.1 reports 96.5% attainment for Qwen1.5-72B on four 80 GB A100s at 0.45 LongBench requests/s, versus 93.5% without state-aware scheduling and 93.0% without peak memory prediction. Across benchmarks, Section 6.2.1 reports 1.06× the average supported request rate of default vLLM at 99% attainment. [PDF page 10](https://proceedings.mlsys.org/paper_files/paper/2025/file/bc82dbfbfa43232be85b8d9838f49c3e-Paper-Conference.pdf#page=10)

## Limits

The ablation leaves the deadline pair unspecified. Historical output lengths may mislead prioritization after workload shifts, and very tight deadlines leave little room for redistribution.

## What to test

Under bursty arrivals and abrupt changes in response length, does SOLA sustain higher goodput than default vLLM at 99% joint attainment?
