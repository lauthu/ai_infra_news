---
id: "7af9b400a22ada01c571f4d4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi25/presentation/guan"
coverage: "paper"
venue: "OSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "OSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi25-guan.pdf"
sha256: "c5b876ee63a99a968c90140b180a4079bf598c55646efc4d655859ccb8d27656"
pages: "17"
design_page: "6"
result_page: "13"
---

# KPerfIR: Towards a Open and Compiler-centric Ecosystem for GPU Kernel Performance Tooling on Modern AI Workloads

[OSDI 2025](https://www.usenix.org/conference/osdi25/presentation/guan) · [OSDI 2025 proceedings PDF](https://www.usenix.org/system/files/osdi25-guan.pdf)

## Bottleneck

Aggregate GPU timings obscure which loop iteration or warp group stalls a pipelined attention kernel. Timestamp instructions can themselves shorten the observed wait while an asynchronous matrix multiplication continues, misleading developers about where to change synchronization.

## Mechanism

KPerfIR inserts named region markers into Triton’s intermediate representation, retaining access to loop structure and warp assignments. Compiler passes lower each marker into separately schedulable counter reads and stores. Each warp group overwrites its oldest records when its shared memory buffer fills. For asynchronous matrix multiplication, the profiler records the launch and brackets the wait barrier. Subtracting the two barrier timestamps cancels their common timing offset. In FlashAttention-3, the trace exposed a consumer barrier delaying value loads. Moving the arrival signal earlier required an extra preload before the loop and allowed the second matrix multiplication to overlap key loading. [PDF page 6](https://www.usenix.org/system/files/osdi25-guan.pdf#page=6)

## Reported evidence

On an NVIDIA H100 with 16 heads of dimension 128, Section 6.2.3 reports kernel throughput gains of 24.1% over the original Triton FlashAttention-3 and 7.6% over the best hand-tuned FlashAttention-3 implementation. The paper does not specify how it aggregates the Figure 12 batch-size and sequence-length sweeps. [PDF page 13](https://www.usenix.org/system/files/osdi25-guan.pdf#page=13)

## Limits

Replay requires enough remaining asynchronous work to hide the inserted record. Shorter waits can become artificial idle periods that distort the reconstructed timeline.

## What to test

Across attention shapes with short waits, does the schedule selected from replayed traces still deliver the highest throughput without instrumentation?
