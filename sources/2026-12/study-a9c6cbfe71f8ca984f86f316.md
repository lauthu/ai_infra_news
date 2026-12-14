---
id: "a9c6cbfe71f8ca984f86f316"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi26/presentation/cui"
coverage: "paper"
venue: "NSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "NSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi26-cui.pdf"
sha256: "f8ea86442448a29b0a48a7ee232b9dd28865fcf6fe3ab4bf1c4cfd5ddfa86e24"
pages: "16"
design_page: "8"
result_page: "12"
---

# FLARE: Anomaly Diagnostics for Divergent LLM Training in GPU Clusters of Thousand-Plus Scale

[NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/cui) · [NSDI 2026 proceedings PDF](https://www.usenix.org/system/files/nsdi26-cui.pdf)

## Bottleneck

Persistent slowdowns in distributed language model training can escape throughput monitoring because model and dataset changes also affect speed. Diagnosing small software regressions across parallel backends requires detailed traces without the storage costs of continuous profiling or modifications to each backend.

## Mechanism

FLARE attaches a daemon to each training process, times selected Python calls and polls GPU events asynchronously. It reconstructs calling relationships from timestamps. When a CPU stall delays kernel submission, queued work can drain, shortening the interval between submission and GPU execution even as other ranks wait. FLARE learns healthy latency distributions for each backend and cluster scale. It flags Wasserstein distances exceeding the largest distance between healthy distributions, then examines preceding Python calls for synchronization or garbage collection. When all ranks hang in the same ring all-reduce, it compares transfer progress across neighboring ranks to identify the stalled connection. [PDF page 8](https://www.usenix.org/system/files/nsdi26-cui.pdf#page=8)

## Reported evidence

Section 7.3.1 reports that FLARE identified unnecessary synchronization from Megatron’s profiling timer during Llama-20B training on 256 H800 GPUs. Disabling the timer raised model FLOPs utilization from 41.4% to 42.5%, a 2.66% relative improvement. Training throughput had shown no clear regression. [PDF page 12](https://www.usenix.org/system/files/nsdi26-cui.pdf#page=12)

## Limits

Variable image resolutions caused a false alarm through uneven computation across ranks. Major architecture changes require fresh calibration. The deployment evaluation does not establish how many regressions went undetected.

## What to test

On unseen multimodal workloads, can FLARE locate deliberately introduced synchronizations without flagging otherwise identical runs with naturally uneven image sizes?
