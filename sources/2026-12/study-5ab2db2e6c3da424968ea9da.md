---
id: "5ab2db2e6c3da424968ea9da"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=meKEKDhdnx"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/5bc342f48de8264779952fac378f96dc-Paper-Conference.pdf"
sha256: "9578f5ca7b78230e0ab97ab43d3431621cfc67d783b35028a93ee99ac54b24f9"
pages: "26"
design_page: "6"
result_page: "8"
---

# Preble: Efficient Distributed Prompt Scheduling for LLM Serving

[ICLR 2025](https://openreview.net/forum?id=meKEKDhdnx) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/5bc342f48de8264779952fac378f96dc-Paper-Conference.pdf)

## Bottleneck

Round-robin routing across model replicas repeats prefill computation for shared prompts. Always routing to the replica with the longest cached prefix can overload one GPU when a prefix becomes popular, increasing queueing and tail latency.

## Mechanism

Preble tracks prefix locations and recent use in global radix trees. When cached tokens outnumber misses, its E2 scheduler selects the lowest-cost replica among those with the longest match. Otherwise, including ties, it first favors a replica whose decoding share exceeds a threshold. If none qualifies, it minimizes estimated GPU time across replicas by adding recent computation, expected recomputation from evictions weighted by reuse frequency, and prefill for uncached tokens. If redirecting future requests proves insufficient and average queueing time doubles, Preble replicates the popular prefix. Local schedulers allocate larger batch quotas to requests with higher cache hit fractions while reserving capacity for lower priorities. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2025/file/5bc342f48de8264779952fac378f96dc-Paper-Conference.pdf#page=6)

## Reported evidence

For program generation, round-robin SGLang’s end-to-end latency was 1.56–1.8 times Preble’s on average and 3–4 times Preble’s at the 99th percentile (Section 4.3). Figure 3 covers Mistral 7B on two or four A6000s and Llama-3 70B on eight H100s. The text does not attribute individual gains to specific request rates. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2025/file/5bc342f48de8264779952fac378f96dc-Paper-Conference.pdf#page=8)

## Limits

Long generations reduce the benefit of prefix reuse. Estimating decoding work from recent average output length can also misrepresent abrupt workload changes.

## What to test

When prefix popularity changes every minute, does Preble still reduce 99th-percentile latency for cache misses against round-robin SGLang at equal arrival rates?
