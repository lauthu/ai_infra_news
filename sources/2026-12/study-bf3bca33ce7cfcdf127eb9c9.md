---
id: "bf3bca33ce7cfcdf127eb9c9"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=9VMW4iXfKt"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/c0c165157df7e3082f9c6d70d3a4b6e9-Paper-Conference.pdf"
sha256: "d473dd05be939beb27f1d9a136f1a9a351c7f2feaf65d48a45f660b9093099c1"
pages: "15"
design_page: "6"
result_page: "9"
---

# R-Sparse: Rank-Aware Activation Sparsity for Efficient LLM Inference

[ICLR 2025](https://openreview.net/forum?id=9VMW4iXfKt) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/c0c165157df7e3082f9c6d70d3a4b6e9-Paper-Conference.pdf)

## Bottleneck

Small-batch decoding repeatedly loads linear-layer weights for each generated token. Modern activation functions retain small negative values, so skipping their channels loses information. Predicting important output channels introduces another source of approximation error.

## Mechanism

R-Sparse thresholds input magnitudes in attention and feed-forward projections during decoding. A custom Triton kernel selectively loads the original weight columns for retained channels, using column-major storage for contiguous access. Smaller inputs form a residual that passes through low-rank weight factors computed offline by singular value decomposition. The two input components sum to the original activation, confining the layer’s approximation error to the residual. An evolutionary search uses perplexity on 16 C4 samples to balance sparse computation and rank across layers without retraining. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2025/file/c0c165157df7e3082f9c6d70d3a4b6e9-Paper-Conference.pdf#page=6)

## Reported evidence

Figure 6 reports generation speed gains over dense Hugging Face inference of up to 42% for Llama-2-7B and 40% for Llama-3-8B at uniform 50% sparsity. Tests used FP32 on one NVIDIA A6000, five 2048-token prompts and 128–2048 generated tokens. Separately, Table 3 reports four-task average accuracy of 67.50% for Llama-2-7B versus 66.25% for activation sparsity alone at 50% and 68.10% for dense inference. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2025/file/c0c165157df7e3082f9c6d70d3a4b6e9-Paper-Conference.pdf#page=9)

## Limits

The detailed timings fall short of the abstract’s 43% claim. Batch size and quantized generation speeds are unreported.

## What to test

Does R-Sparse improve batch-one generation speed over an optimized four-bit dense baseline on the target edge device at comparable accuracy?
