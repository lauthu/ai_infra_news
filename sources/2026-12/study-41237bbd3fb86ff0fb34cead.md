---
id: "41237bbd3fb86ff0fb34cead"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790240"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "Public repository copy"
evidence_url: "https://ina.kaist.ac.kr/assets/bibliography/Trinity.pdf"
sha256: "ff4e0b8b7f67a010765245c9bd0c0694637b5b7f2a2cb25b0ddaef653a525c2b"
pages: "30"
design_page: "10"
result_page: "11"
---

# Trinity: Three-Dimensional Tensor Program Optimization via Tile-level Equality Saturation

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790240) · [Public repository copy](https://ina.kaist.ac.kr/assets/bibliography/Trinity.pdf)

## Bottleneck

Transformer attention can reuse each head’s projections on chip if the compiler coordinates algebraic rewrites with loop scheduling. Fixing operator boundaries first can force intermediate writes and extra kernel launches. Exhaustively searching joint alternatives becomes impractical as operators accumulate.

## Mechanism

Trinity uses equality saturation to represent equivalent programs in a shared graph of tile loads, stores, arithmetic and loops. It propagates stored expressions to matching loads and rejects loop transformations that could reorder conflicting memory accesses. In vanilla attention, it accumulates weighted values and the softmax denominator together, deferring division until both are complete. Reindexing projection and attention loops with equal iteration counts then lets one kernel feed each head’s projections directly into attention. Trinity shortlists loop structures by kernel count, minimizes arithmetic per compute unit within each structure and profiles the resulting Triton kernels. [PDF page 10](https://ina.kaist.ac.kr/assets/bibliography/Trinity.pdf#page=10)

## Reported evidence

Section 6.2 reports a 1.71× speedup over TensorRT for vanilla attention and 1.43× for Pre-Norm on an 80 GB NVIDIA H100. Both used LLaMA3 8B dimensions to verify 16 tokens following a 1,008-token prefix. The evaluation reports minimum latency across three runs. Full-model latency is unavailable. [PDF page 11](https://ina.kaist.ac.kr/assets/bibliography/Trinity.pdf#page=11)

## Limits

Applying all rewrite rules uniformly for up to ten iterations struggles with combined attention and feedforward programs. Kernel-count pruning can also discard faster schedules before profiling.

## What to test

Across production prefix lengths, how many verification steps must reuse each compiled kernel before its latency savings repay tuning costs relative to TensorRT?
