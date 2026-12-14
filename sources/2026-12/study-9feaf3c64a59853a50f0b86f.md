---
id: "9feaf3c64a59853a50f0b86f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/56280ad5fb53967fd55e4ba1b1cfc418-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/56280ad5fb53967fd55e4ba1b1cfc418-Paper-Conference.pdf"
sha256: "4180bff9e875cd37fc0df36eb70b5930df2f4f70127d730c2f26ef69884f3812"
pages: "14"
design_page: "6"
result_page: "10"
---

# ProTrain: Efficient LLM Training via Automatic Memory Management

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/56280ad5fb53967fd55e4ba1b1cfc418-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/56280ad5fb53967fd55e4ba1b1cfc418-Paper-Conference.pdf)

## Bottleneck

Data-parallel language model training must fit model states and activations into limited GPU memory. Activation swapping competes with parameter prefetching for host bandwidth, while recomputation saves memory at additional compute cost. Tuning these choices independently can stall training or exhaust memory.

## Mechanism

ProTrain profiles one execution trace, measuring memory peaks within operators and between instrumented modules to capture temporary allocations and otherwise overlooked operations. It packs model states in execution order, keeps early chunks resident on GPUs and prefetches partitioned chunks into reusable buffers. Interleaving activation swapping with checkpointing prevents pending transfers from accumulating. Cost models jointly search the counts of resident chunks, buffers, swapped blocks and checkpointed blocks. The search rejects configurations exceeding memory capacity and selects the shortest predicted iteration, favoring recomputation when parameter transfers saturate bandwidth. [PDF page 6](https://proceedings.mlsys.org/paper_files/paper/2026/file/56280ad5fb53967fd55e4ba1b1cfc418-Paper-Conference.pdf#page=6)

## Reported evidence

Table 3 reports LLaMA-13B training at sequence length 1,024 on four 80 GB NVIDIA A100 GPUs. ProTrain achieved 6,471.32 tokens/s versus 4,980.91 for Colossal-AI with CPU offloading and 4,404.30 without it. Maximum supported batch sizes were 228, 220 and 32 respectively. The table does not identify the batch size producing each throughput measurement. [PDF page 10](https://proceedings.mlsys.org/paper_files/paper/2026/file/56280ad5fb53967fd55e4ba1b1cfc418-Paper-Conference.pdf#page=10)

## Limits

The search assumes repeatable operator execution order and leaves the parallelism strategy to the user. The main throughput comparisons use a fixed sequence length.

## What to test

At 4,096 tokens and a fixed global batch size, how close is ProTrain’s selected configuration to the fastest measured configuration that fits on the same four A100s?
