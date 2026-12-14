---
id: "e8ef8a349be11d9d5a3701c8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3828738"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "NAIC workshop · OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202211219"
sha256: "3eb04c0f19be2d82729972e6852497354081eff5bdc02980382695ca66671314"
pages: "1"
design_page: "1"
result_page: "1"
---

# GPU-Centric Stateless LLM Serving With GIGANETS

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3828738) · [NAIC workshop · OpenAlex abstract](https://api.openalex.org/works/W7202211219)

## Bottleneck

Keeping a session’s key and value cache on one GPU restricts where subsequent requests can run. Moving the cache to remote memory risks leaving GPUs idle during retrieval.

## Mechanism

Any GPU can access a shared remote cache through GPUDirect RDMA. Scatter/gather transfers bypass the CPU and host memory. Session metadata supports proactive reads that overlap with prefill computation or use available scheduling time. [Abstract](https://api.openalex.org/works/W7202211219)

## Reported evidence

On four H800 nodes, throughput reached 2.4 queries per second versus 1.8 for disaggregated prefill and decode with sticky sessions. The authors report 33% higher throughput and 1.75× lower 95th-percentile time per output token. Separately, application reads reached 52.4 GB/s on the 4×200 Gbps testbed. [Abstract](https://api.openalex.org/works/W7202211219)

## Limits

The abstract attributes the gain to scheduling flexibility but provides neither the workload mix nor a comparison isolating scheduling from transport improvements.

## What to test

With remote storage and readahead held constant, how much does removing session affinity improve tail latency as session lengths become more uneven?
