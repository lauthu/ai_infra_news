---
id: "0faac772eec9e2c4caa5cfe5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790236"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "arXiv:2504.14489v3 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2504.14489v3"
sha256: "9198bd6c062f19ce8a8ca7852d43826b756d13d432a9098caab6b2f3d402027f"
pages: "18"
design_page: "7"
result_page: "11"
---

# Towards High-Goodput LLM Serving with Prefill-decode Multiplexing

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790236) · [arXiv:2504.14489v3 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2504.14489v3)

## Bottleneck

In multi-turn inference, long prefills can interrupt token generation. Splitting prefills into small chunks limits GPU utilization and repeatedly reads cached context. Separating the phases across GPUs can leave compute idle and reduce the cache capacity available for reuse.

## Mechanism

MuxWise assigns prefill and decode to different groups of streaming multiprocessors on each GPU while retaining a shared KV cache. It predicts decode latency in isolation and applies the largest slowdown observed in the corresponding profiling grid cell. The dispatcher reserves enough compute for decode to meet its deadline and assigns the remainder to prefill. It launches groups of transformer layers sized to span a decode iteration and polls completion events before merging finished prefills into the decode batch. A short request can interrupt a long prefill at a layer boundary if the interrupted request can still meet its first-token deadline. [PDF page 7](https://arxiv.org/pdf/2504.14489v3#page=7)

## Reported evidence

For Llama-70B on eight 80 GB A100 GPUs, Figure 15b reports 3.06× the goodput of SGLang chunked prefill and 1.62× that of SGLang-PD using Tool&Agent requests with Poisson arrivals and a 100 ms limit on the 99th-percentile intertoken delay. [PDF page 11](https://arxiv.org/pdf/2504.14489v3#page=11)

## Limits

The contention estimate protects decode only. First-token deadlines have no general guarantee, and the measured slowdown maxima depend on the profiled workload and hardware.

## What to test

Does MuxWise retain its goodput advantage when bursty arrivals and long reused contexts must satisfy both first-token and intertoken deadlines?
