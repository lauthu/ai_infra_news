---
id: "a3b76db8b6d9815a14490baf"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/liu-guangda"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-liu-guangda.pdf"
sha256: "1e8cb13e4dfc02f1e70fbfa2b0847c50aa80f12c09e0ed0ae1779721eaddca0a"
pages: "22"
design_page: "7"
result_page: "12"
---

# ECHO: Efficient KV Cache Offloading with Lossless Prefetching for Serving Native Sparse Attention LLMs

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/liu-guangda) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-liu-guangda.pdf)

## Bottleneck

Native sparse attention reads selected tokens, yet both the latent cache and indexer keys grow with context length, limiting concurrent requests. Offloading frees GPU memory but ordinarily delays transfers until the indexer finishes ranking tokens.

## Mechanism

ECHO keeps indexer keys on the GPU and backs the latent cache with host memory. Fixed-length per-layer mappings allow eviction and recall inside a captured GPU graph. During decoding, an exponential moving average predicts the kth-highest score. The fused indexer prefetches entries exceeding that threshold and caps transfers when the prediction is too low. During prefill, a coarse score histogram identifies candidates for one query block while the next block is processed. Both paths fetch every missing entry after exact top-k selection, preserving the model’s selection despite prediction errors. [PDF page 7](https://www.usenix.org/system/files/osdi26-liu-guangda.pdf#page=7)

## Reported evidence

In Figure 12(a), eight 96 GB H20 GPUs ran 4-bit DeepSeek-V3.2-Exp with precomputed caches. With all 318 InfiniteBench requests arriving together, 80K–100K input tokens and 256 output tokens each, ECHO achieved up to 2.15× SGLang’s generation throughput. Enabling decoding prefetching alone added up to 4% in Figure 19. [PDF page 12](https://www.usenix.org/system/files/osdi26-liu-guangda.pdf#page=12)

## Limits

With uncapped outputs, ECHO trailed SGLang by 1.74% on Code.Run. The study provides no end-to-end ablation of prefill prefetching.

## What to test

With live prefill and uncapped generations, how much throughput advantage survives at the same 99th-percentile inter-token latency as SGLang?
