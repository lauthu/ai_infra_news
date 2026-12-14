---
id: "3c64bd94cafd55b28666e61f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi25/presentation/wu-mengdi"
coverage: "paper"
venue: "OSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "OSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi25-wu-mengdi.pdf"
sha256: "4ff5da93050019156cf97e6e9706d752efe1bb8bed61b5a82de73db39500b3b3"
pages: "19"
design_page: "6"
result_page: "14"
---

# Mirage: A Multi-Level Superoptimizer for Tensor Programs

[OSDI 2025](https://www.usenix.org/conference/osdi25/presentation/wu-mengdi) · [OSDI 2025 proceedings PDF](https://www.usenix.org/system/files/osdi25-wu-mengdi.pdf)

## Bottleneck

Optimizing schedules for fixed kernels misses algebraic changes that enable fusion. RMSNorm followed by matrix multiplication involves two reductions, ordinarily forcing separate kernels to exchange the normalized tensor through device memory.

## Mechanism

Mirage enumerates bounded kernel and block graphs, pruning partial graphs whose abstract expressions cannot contribute to the target under its algebraic axioms. Rules construct thread graphs. For RMSNorm, every element in a row shares a divisor, allowing division to follow matrix multiplication. One kernel accumulates squared inputs and weighted dot products concurrently, then finishes normalization in registers. Since the abstraction can conflate row and column reductions, Mirage separately checks candidate equivalence over two finite fields and screens for floating-point errors before optimizing layouts and memory allocation. [PDF page 6](https://www.usenix.org/system/files/osdi25-wu-mengdi.pdf#page=6)

## Reported evidence

Section 3 reports 1.5× speedup on NVIDIA A100 and 1.9× on H100 for fused RMSNorm and matrix multiplication over unspecified handwritten kernels. Table 5 reports RMSNorm search taking 28 seconds with an 11-operator block limit versus over 10 hours without expression pruning. Across four models, Figure 11 reports 0.9–1.9× end-to-end inference speedups over native PyTorch CUDA kernels without a device breakdown. [PDF page 14](https://www.usenix.org/system/files/osdi25-wu-mengdi.pdf#page=14)

## Limits

The implementation performs one randomized trial with primes 227 and 113. The theoretical guarantee of arbitrarily low false acceptance requires sufficiently large primes and repeated trials on restricted programs.

## What to test

Does fused RMSNorm retain its H100 advantage over compiled PyTorch while matching a high-precision reference for extreme input magnitudes?
