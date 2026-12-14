---
id: "c3667585ed6e8b0dc4ba9ed5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3731569.3764798"
coverage: "paper"
venue: "SOSP"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Collective Communication | KV Cache"
version: "Public manuscript"
evidence_url: "https://storage.googleapis.com/yuke_profile/sosp25ae-paper4.pdf"
sha256: "28c43d57d66868be6cea30b4c077af97edc4185f3fdda474a8d7ac9bfd23b8d2"
pages: "14"
design_page: "6"
result_page: "11"
---

# Mercury: Unlocking Multi-GPU Operator Optimization for LLMs via Remote Memory Scheduling

[SOSP 2025](https://doi.org/10.1145/3731569.3764798) · [Public manuscript](https://storage.googleapis.com/yuke_profile/sosp25ae-paper4.pdf)

## Bottleneck

Multi-GPU attention and matrix multiplication can exhaust local memory when every device replicates shared inputs. Moving smaller shards between devices saves memory, but a fixed communication pattern can expose slow inter-node transfers and leave computation waiting.

## Mechanism

Mercury represents computation and remote memory access in the same loop structure. It maps parallel loops to network hierarchy levels and marks buffers for sharding or replication. A cyclic shift starts each worker at a different shared input tile. Wrapping around preserves coverage of every tile while workers exchange shards and compute concurrently. The compiler derives sends and receives from shifted indices and selects collectives from buffer layouts. A sharded reduction output, for example, permits ReduceScatter. The tuner rejects schedules exceeding per-device memory and measures the remaining candidates on hardware. [PDF page 6](https://storage.googleapis.com/yuke_profile/sosp25ae-paper4.pdf#page=6)

## Reported evidence

Figure 10 reports an average 2.91× attention speedup against RingAtten, Ulysses and USP across H100 and A100 configurations with 4K tokens per GPU or 32K total. In Figure 11, Mercury ran multi-head attention at 2 million tokens on two nodes with four H100s each. All three baselines exhausted memory. The batch size for this test is unspecified. [PDF page 11](https://storage.googleapis.com/yuke_profile/sosp25ae-paper4.pdf#page=11)

## Limits

The speed advantage narrows above one million tokens as computation dominates. The model benchmark covers only one Transformer layer.

## What to test

Does Mercury retain its latency advantage across a complete model when adjacent operators require different sharding layouts?
