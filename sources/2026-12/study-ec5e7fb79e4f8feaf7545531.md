---
id: "ec5e7fb79e4f8feaf7545531"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi25/presentation/xu-guanbin"
coverage: "paper"
venue: "NSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "NSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi25-xu-guanbin.pdf"
sha256: "6c3ba0f6e7ec0e7a08121b14b8a3e09ea64051ebbdd590ce7ab83f8c8264a039"
pages: "18"
design_page: "10"
result_page: "12"
---

# AutoCCL: Automated Collective Communication Tuning for Accelerating Distributed and Parallel DNN Training

[NSDI 2025](https://www.usenix.org/conference/nsdi25/presentation/xu-guanbin) · [NSDI 2025 proceedings PDF](https://www.usenix.org/system/files/nsdi25-xu-guanbin.pdf)

## Bottleneck

Distributed training collectives compete with concurrent computation for GPU cores, cache and memory bandwidth. The best NCCL configuration varies with message size, participating GPUs and interference. Exhaustively testing millions of parameter combinations can take hours for a single communication task.

## Mechanism

AutoCCL identifies tasks by collective type, message size and group membership. A group leader searches each combination of algorithm, protocol and transport separately. Within each combination, it adjusts channel count, threads per block and chunk size one at a time, exploiting the observation that bandwidth generally rises before flattening or falling. Each repeated collective advances the search under actual training interference. When bandwidth stops improving, the search switches dimensions. Workers initially use NCCL defaults. Synchronous broadcasts ensure that every participant adopts the same updated configuration. [PDF page 10](https://www.usenix.org/system/files/nsdi25-xu-guanbin.pdf#page=10)

## Reported evidence

On eight A40 GPUs connected through PCIe 4.0 without concurrent computation, Figure 7 reports average bandwidth gains over NCCL of 22.66% for AllGather and 27.52% for ReduceScatter. Across three language models and VGG-19, the authors report an average training speed improvement of 16.7% over NCCL, including tuning overhead. [PDF page 12](https://www.usenix.org/system/files/nsdi25-xu-guanbin.pdf#page=12)

## Limits

On compute-dominated NVLink workloads, allocating more resources to communication can slow overlapping computation. Maximizing collective bandwidth can therefore yield modest training gains. Run-to-run variability is unavailable.

## What to test

If the same collective overlaps different kernels after tuning, does AutoCCL still reduce training iteration time relative to NCCL?
