---
id: "2e68d90c40fcf2cf5e629b36"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/cheng"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving | Collective Communication"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-cheng.pdf"
sha256: "313d387c40b3ff4d46a027624b3101485dc7cd012164d59ae64bac8b59206ec9"
pages: "19"
design_page: "6"
result_page: "11"
---

# MPK: A Compiler and Runtime for Mega-Kernelizing Tensor Programs

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/cheng) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-cheng.pdf)

## Bottleneck

Launching a separate GPU kernel for each inference operator forces dependent operations to wait for complete outputs. An all-reduce can consequently sit idle even when its input tiles are ready. Removing these barriers requires enforcing finer dependencies without introducing excessive scheduling overhead or load imbalance.

## Mechanism

MPK partitions operator outputs into disjoint tiles and creates synchronization events wherever producer and consumer regions overlap. It merges events with identical producer or consumer sets and inserts empty tasks at remaining forks and joins to bound dependency metadata. A persistent kernel divides streaming multiprocessors between workers and schedulers. Events release dependent work only after every required producer finishes, allowing communication on completed tiles to overlap computation elsewhere. Predictable tasks enter worker queues in advance. Variable-duration attention and its downstream operations use dynamic dispatch until a global barrier clears accumulated imbalance. [PDF page 6](https://www.usenix.org/system/files/osdi26-cheng.pdf#page=6)

## Reported evidence

Section 6.3 reports 12.5 ms per decoded token for MPK versus 14.5 ms for vLLM and SGLang on a single A100 running Qwen3-8B in bfloat16 at batch size one. Offline requests contained 64 prompt tokens and generated 1,024 tokens. [PDF page 11](https://www.usenix.org/system/files/osdi26-cheng.pdf#page=11)

## Limits

The most register-intensive task determines register allocation throughout the kernel. Fixed-length offline workloads also leave latency under irregular request arrivals unmeasured.

## What to test

Does MPK retain its decoding latency advantage over SGLang under bursty arrivals with mixed prompt lengths and concurrent prefill work?
