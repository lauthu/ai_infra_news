---
id: "f0797ec5d9dc29df0ccc6359"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3808280"
coverage: "paper"
venue: "PLDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "Public repository copy"
evidence_url: "https://tyler-utah.github.io/files/kuiper.pdf"
sha256: "c012f30282e167057b7916e02310eeccf25acbeaeee2dc10c144b5942b2930b4"
pages: "25"
design_page: "9"
result_page: "20"
---

# Kuiper: Correct and Efficient GPU Programming with Dependent Types and Separation Logic

[PLDI 2026](https://doi.org/10.1145/3808280) · [Public repository copy](https://tyler-utah.github.io/files/kuiper.pdf)

## Bottleneck

Optimizing tiled matrix multiplication changes how threads share inputs, synchronize and divide output cells. Proving each thread computes its assigned result leaves open whether the launch covers every cell exactly once and respects memory visibility.

## Mechanism

Kuiper extends Pulse separation logic in F∗ with location-aware permissions. The host can establish ownership of device arrays without gaining direct access. A launch proof distributes shared input permissions and exclusive output permissions across threads. At each barrier, the proof must establish that permissions surrendered by the block suffice for the next iteration. A universal separating conjunction combines thread results into a kernel specification. Injective index mappings keep distinct matrix cells separate even for noncontiguous tiles. Dependent types constrain layouts and tile dimensions so one proof supports multiple specialized CUDA implementations. [PDF page 9](https://tyler-utah.github.io/files/kuiper.pdf#page=9)

## Reported evidence

Section 5 reports that tuned TensorCore2D multiplication of 4096 × 4096 matrices reached about 87% of cuBLAS throughput on the RTX 3050, 78% on the A6000 and about 40% on the A100. BlockTiling2D reached 86% to 111% of cuBLAS across these GPUs and matched handwritten CUDA within a few percent. Benchmark precisions are unspecified. [PDF page 20](https://tyler-utah.github.io/files/kuiper.pdf#page=20)

## Limits

The model checks barrier counts but cannot enforce identical barrier instructions across threads. It also leaves warp participation in tensor core operations unchecked and provides no floating-point error bounds.

## What to test

How much of the A100 throughput gap closes if Kuiper adds verified asynchronous copies into shared memory at matched precision?
