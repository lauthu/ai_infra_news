---
id: "b7dc330b7b7f9338ab2b1e27"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829159"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202171793"
sha256: "a117e66a061edbe9540030ac1fcf3e413aea8e67f2ae2fc6a6622e556c062517"
pages: "1"
design_page: "1"
result_page: "1"
---

# DualPath: Accelerating Agentic LLM Inference by Harvesting Disaggregated KV-Cache Storage I/O

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829159) · [OpenAlex abstract](https://api.openalex.org/works/W7202171793)

## Bottleneck

In multi-turn agentic inference, fetching cached keys and values saturates prefill engines’ storage interfaces while decode engines’ storage interfaces remain idle, constraining overall throughput.

## Mechanism

DualPath retains direct storage reads into prefill engines and adds a route through decode engines. Decode engines fetch cache data from storage and forward it to prefill engines using RDMA over the compute network. A global scheduler balances load across both groups. [Abstract](https://api.openalex.org/works/W7202171793)

## Reported evidence

Across three models with production agentic workloads, DualPath improved offline throughput by up to 1.87× on the authors’ in-house system and online serving throughput by an average of 1.96× while meeting service objectives. [Abstract](https://api.openalex.org/works/W7202171793)

## Limits

The abstract omits hardware, baseline configuration and latency thresholds. It provides no interference measurements when model communication already occupies the compute network.

## What to test

With the compute network near saturation, does enabling the decode-side loading path improve online throughput over direct loading alone at identical tail latency limits?
