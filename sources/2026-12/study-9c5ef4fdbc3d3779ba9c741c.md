---
id: "9c5ef4fdbc3d3779ba9c741c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/c7b9810b2e27bccdc8d605a3a54c8cd6-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/c7b9810b2e27bccdc8d605a3a54c8cd6-Paper-Conference.pdf"
sha256: "1248096b6ddde7bf1abfab8678ff232eb7ef6bee21b4f410a4e484009f000412"
pages: "23"
design_page: "9"
result_page: "10"
---

# WINA: Weight Informed Neuron Activation for Accelerating Large Language Model Inference

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/c7b9810b2e27bccdc8d605a3a54c8cd6-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/c7b9810b2e27bccdc8d605a3a54c8cd6-Paper-Conference.pdf)

## Bottleneck

Training-free activation sparsity can reduce work in language model linear layers, but ranking inputs solely by magnitude can discard small activations whose associated weight columns strongly influence the output. Approximation errors become increasingly costly at aggressive sparsity levels.

## Mechanism

WINA applies an offline weight transformation to promote column orthogonality and precomputes each column’s Euclidean norm. During inference, it multiplies each activation magnitude by its corresponding column norm and retains the K highest scores. A sparse Triton matrix-vector kernel skips the remaining columns. Layer-specific retention budgets accommodate differences in sensitivity. With orthogonal columns, the discarded contributions add independently in squared output error, making this ranking optimal for a single linear layer at fixed K. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/c7b9810b2e27bccdc8d605a3a54c8cd6-Paper-Conference.pdf#page=9)

## Reported evidence

Figure 4 reports kernel speedups over dense multiplication of approximately up to 42% on A100 and 57% on RTX PRO 6000 Blackwell for a 5120×17920 matrix across batch sizes 1, 64 and 256, comparable to TEAL. Separately, Table 9 reports LongBench scores of 19.54 for WINA and 17.88 for TEAL at 65% sparsity on Llama-2-7B with 4K context. End-to-end decoding latency is unavailable. [PDF page 10](https://proceedings.iclr.cc/paper_files/paper/2026/file/c7b9810b2e27bccdc8d605a3a54c8cd6-Paper-Conference.pdf#page=10)

## Limits

The multilayer proof drops cross terms for a product of two matrices even though only the second must have orthogonal columns. This leaves the claimed optimality of the multilayer bound insufficiently justified.

## What to test

At matched LongBench quality, does WINA reduce end-to-end decoding time per token versus TEAL as batch size increases?
