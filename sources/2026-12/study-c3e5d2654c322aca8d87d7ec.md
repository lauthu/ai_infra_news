---
id: "c3e5d2654c322aca8d87d7ec"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/8c22e5e918198702765ecff4b20d0a90-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/8c22e5e918198702765ecff4b20d0a90-Paper-Conference.pdf"
sha256: "90a288aee24a9526693033c154d01f4da88628a780de9a7fb6a88199d7553d2f"
pages: "24"
design_page: "5"
result_page: "7"
---

# Reconstructing KV Caches with Cross-Layer Fusion for Enhanced Transformers

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/8c22e5e918198702765ecff4b20d0a90-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/8c22e5e918198702765ecff4b20d0a90-Paper-Conference.pdf)

## Bottleneck

Storing independent keys and values at every decoder layer makes long-context inference memory intensive. Sharing both from one earlier layer saves space but can lose information because upper-layer keys and values favor different source layers.

## Mechanism

FusedKV stores caches for the lower half of the decoder. Each upper layer independently reconstructs keys and values on demand using learned channel weights for the first and last storage layers. This avoids building separate upper-layer prompt caches. Each pair of rotary key coordinates must share a weight. Unequal weights introduce dependence on the sum of token positions. Equal weights preserve relative position dependence and allow fusion of already rotated keys. FusedKV-Lite avoids the extra reads by taking keys directly from the last storage layer and values from the first. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2026/file/8c22e5e918198702765ecff4b20d0a90-Paper-Conference.pdf#page=5)

## Reported evidence

Table 2 reports WikiText perplexity of 13.33 for 1.5B FusedKV versus 13.67 for Vanilla at half the cache size. Evaluation hardware is unspecified. Separately, Table 10 uses InferSim for a compute-bound 48-head configuration based on the NVIDIA H20 compute-to-memory ratio. With 32K input and 2K output tokens, fusion reduced estimated first-token latency from 1,671.68 to 844.38 ms versus multi-head latent attention alone. Both required 61.17 ms per output token. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/8c22e5e918198702765ecff4b20d0a90-Paper-Conference.pdf#page=7)

## Limits

Additional cache reads raised time per output token to approximately 1.5 times Vanilla in the memory-bound setting of Figure 5.

## What to test

On deployment hardware, at what batch sizes and context lengths does FusedKV-Lite outperform learned fusion in completed requests per second at comparable answer quality?
