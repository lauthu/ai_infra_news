---
id: "e0eab97adc813712a1c9caf6"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3689031.3696074"
coverage: "paper"
venue: "EuroSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | LLM Serving"
version: "Public repository copy"
evidence_url: "https://chenwenyan.github.io/assets/pdf/mudi.pdf"
sha256: "af8e10458041844a7814f87ba45437a30458e5f661f39f9654944340e9d52147"
pages: "16"
design_page: "8"
result_page: "11"
---

# Multiplexing Dynamic Deep Learning Workloads with SLO-awareness in GPU Clusters

[EuroSys 2025](https://doi.org/10.1145/3689031.3696074) · [Public repository copy](https://chenwenyan.github.io/assets/pdf/mudi.pdf)

## Bottleneck

Inference services reserve GPU capacity for demand spikes while training jobs wait for resources. Sharing can raise tail latency through contention, and changing inference batch sizes or GPU allocations alters which training jobs can safely share a device.

## Mechanism

Mudi fits two linear segments to each inference service's 99th-percentile latency as GPU allocation varies. It learns to predict their slopes and breakpoint from inference batch size and the training model's layer counts. For an incoming job, it selects the device with the smallest average predicted slope across candidate batch sizes. A local controller uses measured training iteration times to search for a batch size satisfying the inference latency constraint. It calculates the minimum feasible GPU share and adds a 10% margin. When demand changes sharply, a replacement inference process takes over with the revised allocation. Mudi pauses training if no feasible configuration remains. [PDF page 8](https://chenwenyan.github.io/assets/pdf/mudi.pdf#page=8)

## Reported evidence

Figure 8 reports an average latency-target violation rate of 0.5% across six inference services and 300 training jobs on twelve 40 GB A100 GPUs, lower than GSLICE, gpulets and MuxFlow for every service. In the separate 1,000-GPU simulation with 5,000 jobs, Figure 9 reports training task completion times up to 2.27× longer with adapted GSLICE than with Mudi. [PDF page 11](https://chenwenyan.github.io/assets/pdf/mudi.pdf#page=11)

## Limits

The simulator derives performance from fitted hardware profiles. Increasing the number of colocated training jobs also increased memory swapping and delayed training completion.

## What to test

With previously unseen training models and repeated inference bursts, can Mudi maintain its tail-latency targets while reducing training completion time against MuxFlow?
