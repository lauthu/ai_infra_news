---
id: "7224ec4c3eb6c4ddbc35cd36"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/tiwari25b.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/tiwari25b/tiwari25b.pdf"
sha256: "bd03fa0774367f71341711f797546bd44002d2325e5db465afa7fcf818400573"
pages: "19"
design_page: "6"
result_page: "17"
---

# QuantSpec: Self-Speculative Decoding with Hierarchical Quantized KV Cache

[ICML 2025](https://proceedings.mlr.press/v267/tiwari25b.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/tiwari25b/tiwari25b.pdf)

## Bottleneck

Long-context decoding repeatedly reads a growing key-value cache. Maintaining a separate draft cache increases memory demand, while dropping historical tokens can remove information needed for summarization and reduce speculative acceptance.

## Mechanism

QuantSpec shares a cache between draft and target models with the same architecture. Prefill encodes older entries as a four-bit approximation and a signed four-bit residual. The draft model uses four-bit weights and reads only the approximation. Verification combines both components to reconstruct eight-bit entries. Two full-precision buffers each hold one quantization group. New proposals enter the second buffer, where verification can discard rejected entries. Once the buffer fills, QuantSpec compresses the older group and rotates the buffers. Rollbacks therefore leave previously compressed groups untouched. The attention kernel processes recent entries separately and applies causal masking only there. [PDF page 6](https://raw.githubusercontent.com/mlresearch/v267/main/assets/tiwari25b/tiwari25b.pdf#page=6)

## Reported evidence

Table 7 reports that Llama-3.1-8B on 128k-token Multi-LexSum inputs reached 1.63× autoregressive decoding speed with QuantSpec on one RTX A6000, using 26.05 GB of peak GPU memory. SnapKV reached 1.06× and used 39.95 GB. Their tuned speculation lengths were six and one tokens respectively. [PDF page 17](https://raw.githubusercontent.com/mlresearch/v267/main/assets/tiwari25b/tiwari25b.pdf#page=17)

## Limits

At 16k context on the same model, QuantSpec used more memory than SnapKV. The 90-token output cap leaves repeated buffer rotations insufficiently tested.

## What to test

Does QuantSpec retain its throughput advantage and full-precision summary quality when generating 2,048-token summaries from 128k-token inputs?
