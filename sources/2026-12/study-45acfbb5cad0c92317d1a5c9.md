---
id: "45acfbb5cad0c92317d1a5c9"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3750514"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | GPU Kernel | Distributed Training"
version: "Public repository copy"
evidence_url: "https://ennanzhai.github.io/pub/sigcomm25-resccl.pdf"
sha256: "26d6e97568cbc7e6a6d211cc0e1ebd7d10e580d8fa0ddad76836412d20c91ce6"
pages: "16"
design_page: "8"
result_page: "13"
---

# ResCCL: Resource-Efficient Scheduling for Collective Communication

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3750514) · [Public repository copy](https://ennanzhai.github.io/pub/sigcomm25-resccl.pdf)

## Bottleneck

Executing collective communication one micro-batch at a time leaves fast links waiting for slower transfers. Additional channels can hide stalls, but dedicated GPU thread blocks occupy resources needed by concurrent training computation even when their connections sit idle.

## Mechanism

ResCCL builds a dependency graph from chunk transfers. Independent micro-batches allow a block to repeat a primitive across batches while preserving producer dependencies within each batch. The scheduler prioritizes less frequently scheduled chunks and defers ready transfers that would reuse a link in the current subpipeline. It translates transfers into send and receive primitives, shares blocks across connections only when their active intervals are disjoint, and generates executable CUDA kernels to eliminate runtime interpretation. [PDF page 8](https://ennanzhai.github.io/pub/sigcomm25-resccl.pdf#page=8)

## Reported evidence

For data-parallel T5 training with 220 million to 3 billion parameters and batch size 16 on two eight-GPU A100 servers, Figure 13 reports 18%–39% higher throughput than native Megatron with NCCL. Separately, Table 3 shows that expert-designed AllReduce on the same topology used 16 communication thread blocks with ResCCL versus 30 with MSCCL. Average block idle time fell from 33.8% to 4.2% of block lifetime. [PDF page 13](https://ennanzhai.github.io/pub/sigcomm25-resccl.pdf#page=13)

## Limits

Small transfers provide fewer micro-batches over which to amortize pipeline startup. On 32 A100 GPUs, expert-designed AllReduce was up to 8.3% slower than MSCCL for buffers below 16 MB.

## What to test

With the target training workload’s actual message sizes and computation overlap, does ResCCL reduce median training step time against MSCCL?
