---
id: "a2a17f76db17d3c9e24ff0a3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi26/presentation/agarwal"
coverage: "paper"
venue: "NSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "NSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi26-agarwal.pdf"
sha256: "aa19a0fe7747285a5d7e263cd0f221311a40022907e7a8c9a2d9d54f65d14733"
pages: "16"
design_page: "7"
result_page: "10"
---

# SYMPHONY: Enabling Compute-Memory Disaggregation in LLM Serving Systems

[NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/agarwal) · [NSDI 2026 proceedings PDF](https://www.usenix.org/system/files/nsdi26-agarwal.pdf)

## Bottleneck

Multi-turn chat and agent workloads retain large caches across unpredictable pauses. Recomputing prior turns wastes compute, while storing caches on individual hosts ties sessions to machines and creates load imbalance. Moving caches between machines on demand delays inference.

## Mechanism

Symphony uses a first keystroke or an upstream agent invocation to anticipate a request. Its scheduler chooses a destination node, supplies the current cache location and routes the eventual request there. The node prioritizes early layers across candidate sessions because inference can start before later layers arrive. Asynchronous reads overlap those remaining transfers with computation. If active decoding needs more memory, the serving engine discards prefetched later layers first without writing them back because host copies remain available. [PDF page 7](https://www.usenix.org/system/files/nsdi26-agarwal.pdf#page=7)

## Reported evidence

Figure 11a reports a 1.4× to 1.9× speedup over vLLM in mean time per output token across user counts for Llama 3.1 8B on ShareGPT. Both systems used eight 80 GB A100 GPUs across two nodes and the same global scheduler. [PDF page 10](https://www.usenix.org/system/files/nsdi26-agarwal.pdf#page=10)

## Limits

ShareGPT lacks timestamps, so the replay estimates reading and typing times. Figure 19 reports that missing 10% of hints raises latency from 21.3 to 24.4 ms per token. Those values imply a 14.6% increase, conflicting with the reported 6%.

## What to test

How much warning does Symphony need to beat InferCept on 99th-percentile time to first token for long sessions at peak load?
