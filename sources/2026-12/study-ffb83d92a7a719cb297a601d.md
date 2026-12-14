---
id: "ffb83d92a7a719cb297a601d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/ea2d9874341c7434707ca897daaf0616-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/ea2d9874341c7434707ca897daaf0616-Paper-Conference.pdf"
sha256: "d75084cca83879c598fdbefb6b9fed644c839cc68da62355a927b4bd0b721068"
pages: "18"
design_page: "6"
result_page: "9"
---

# DASH: Deterministic Attention Scheduling for High-throughput Reproducible LLM Training

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/ea2d9874341c7434707ca897daaf0616-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/ea2d9874341c7434707ca897daaf0616-Paper-Conference.pdf)

## Bottleneck

Partitioning attention backpropagation across key-value tiles distributes contributions to each query gradient across GPU multiprocessors. Floating-point addition depends on order. Deterministic FlashAttention-3 serializes updates, leaving multiprocessors idle when their schedules converge on the same query tile.

## Mechanism

DASH models computation and reduction dependencies as a graph. Each key-value tile stays on one multiprocessor so its key and value gradients remain in registers. For full attention, multiprocessors start at different query tiles and traverse them cyclically. A semaphore enforces the resulting fixed accumulation order for each query gradient. For causal masks, DASH pairs long and short workloads and logically folds the remaining triangles into a square without moving data. A simpler alternative reverses query traversal so short tasks release resources for the next head earlier. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/ea2d9874341c7434707ca897daaf0616-Paper-Conference.pdf#page=6)

## Reported evidence

On NVIDIA H800 GPUs, DASH increased attention backward throughput by up to 1.28× over deterministic FlashAttention-3. Figure 10a reports 2% to 10% speedups for complete causal transformer blocks, including forward and backward passes, at batch size one and sequence lengths of 8k, 16k and 32k. Full training step timings are unavailable. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/ea2d9874341c7434707ca897daaf0616-Paper-Conference.pdf#page=9)

## Limits

The scheduling model assumes free synchronization. Full-mask shifting slightly trails the baseline at 16,384 tokens. At causal head dimension 128, register spills make reverse traversal faster than symmetric shifting.

## What to test

Does selecting schedules by head dimension improve full training throughput while preserving bitwise identical gradients across repeated runs?
