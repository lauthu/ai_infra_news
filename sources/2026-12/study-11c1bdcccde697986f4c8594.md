---
id: "11c1bdcccde697986f4c8594"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap744.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "arXiv:2504.09775v6 preprint, title matched to SC 2026"
evidence_url: "https://arxiv.org/pdf/2504.09775v6"
sha256: "f2dae47fa605c537a8b1c2469d0ecf96e15f819a087548b9fc7cac64f20de29d"
pages: "12"
design_page: "5"
result_page: "9"
---

# MIST: A Co-Design Framework for Heterogeneous, Multi-Stage LLM Inference

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap744.html) · [arXiv:2504.09775v6 preprint, title matched to SC 2026](https://arxiv.org/pdf/2504.09775v6)

## Bottleneck

Choosing hardware for multi-stage inference requires balancing prefill capacity, decode bandwidth and cache transfer costs against latency targets. In code generation with extensive prefix reuse, roughly 10% of requests still require full recomputation over long contexts. These requests can determine how much prefill capacity a deployment needs.

## Mechanism

MIST replays request traces through a discrete-event simulator. A coordinator routes each stage to a client whose scheduler orders requests, forms batches and manages cache blocks. Hardware models estimate execution time for each step. New arrivals wait for the current step to finish. When stages occupy different clients, the simulator models transfer size, granularity and network contention before allowing the destination to begin processing. The deployment search uses AIConfigurator roofline estimates to compare accelerator combinations consistently. [PDF page 5](https://arxiv.org/pdf/2504.09775v6#page=5)

## Reported evidence

For Qwen3-32B generation on GitHub Code at 100 requests per second, the search imposed a 1.5 s limit on 99th-percentile time to first token. Figure 8 projects 49.3% more tokens per dollar at 34.4% lower deployment cost for one Etched prefill client and three TPUv6e decode clients versus four TPUv7 clients using chunked batching. All clients used two-way tensor parallelism. [PDF page 9](https://arxiv.org/pdf/2504.09775v6#page=9)

## Limits

The Etched model assumes five times the compute units of GB300 with similar memory and networking. Its rental price is estimated, and direct measurements of the mixed deployment are unavailable.

## What to test

Does the mixed deployment retain its cost advantage and meet the latency target when long cache misses arrive in bursts?
