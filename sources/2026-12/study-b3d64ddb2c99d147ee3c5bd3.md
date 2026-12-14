---
id: "b3d64ddb2c99d147ee3c5bd3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759774"
coverage: "paper"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | GPU Kernel"
version: "Public repository copy"
evidence_url: "https://beyondmoore.com/_file/assets/preprint-pdfs/SC25_Inno4Scale_aCG.6fc2df87.pdf"
sha256: "6fc2df87545d246fc50ee86ded10348aee4d9178415d245b702b67ed1dc0e802"
pages: "13"
design_page: "6"
result_page: "9"
---

# CPU- and GPU-initiated Communication Strategies for Conjugate Gradient Methods on Large GPU Clusters

[SC 2025](https://doi.org/10.1145/3712285.3759774) · [Public repository copy](https://beyondmoore.com/_file/assets/preprint-pdfs/SC25_Inno4Scale_aCG.6fc2df87.pdf)

## Bottleneck

Distributed conjugate gradient solvers perform little arithmetic between global dot-product reductions and irregular exchanges of vector entries. Host synchronization can dominate as each GPU receives less work, yet moving the solver onto the GPU sacrifices access to optimized vendor kernels.

## Mechanism

Host-initiated aCG keeps scalar coefficients on the GPU and computes them inside vector updates. With NCCL, a secondary stream exchanges packed entries while the default stream multiplies the local matrix partition. An event delays work requiring remote entries until they arrive. The monolithic variant runs the loop in one GPU kernel. A single thread invokes NVSHMEM for scalar reductions. Thread blocks signal message delivery, and receivers acknowledge unpacking before senders reuse buffers. Pipelining combines two reductions into one at the cost of three additional vector updates per iteration. [PDF page 6](https://beyondmoore.com/_file/assets/preprint-pdfs/SC25_Inno4Scale_aCG.6fc2df87.pdf#page=6)

## Reported evidence

On 16 NVIDIA H100 GPUs at MareNostrum 5, Table 3 reports standard heart15 solve times of 1.09 seconds for aCG with MPI, 1.11 seconds with NCCL, 1.46 seconds with NVSHMEM and 1.27 seconds for PETSc. At 256 GPUs, MPI was about 10% faster than NCCL on heart15, while NCCL was about 5–10% faster on poisson1d. [PDF page 9](https://beyondmoore.com/_file/assets/preprint-pdfs/SC25_Inno4Scale_aCG.6fc2df87.pdf#page=9)

## Limits

The custom sparse multiplication kernel and lack of proxy-free networking prevent isolation of the benefit from GPU initiation.

## What to test

With matched sparse kernels and partitions, does proxy-free NVSHMEM beat MPI on heart15 beyond 256 GPUs?
