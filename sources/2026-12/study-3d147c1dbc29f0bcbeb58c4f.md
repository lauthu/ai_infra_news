---
id: "3d147c1dbc29f0bcbeb58c4f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/luo25f.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | GPU Kernel | Distributed Training"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/luo25f/luo25f.pdf"
sha256: "5b7cfdb82806707d080982b186caddf272159601c2b8bc85eab03ba326991f30"
pages: "19"
design_page: "4"
result_page: "2"
---

# Occult: Optimizing Collaborative Communications across Experts for Accelerated Parallel MoE Training and Inference

[ICML 2025](https://proceedings.mlr.press/v267/luo25f.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/luo25f/luo25f.pdf)

## Bottleneck

Expert-parallel mixture-of-experts models commonly dispatch one token copy per selected expert, even when several experts share a GPU. Redundant all-to-all traffic limits large-batch training, long-prompt prefilling and concurrent decoding. Restricting destinations further risks changing model predictions.

## Mechanism

Occult dispatches one copy per destination GPU. Two bidirectional index matrices map original tokens to destination copies and then to local expert computations. Sparse matrix multiplication kernels expand tokens for expert processing and aggregate weighted outputs locally before the return exchange. Summing those partial results preserves the original weighted expert sum. A profiling pass groups frequently co-activated experts on the same device. Optional pruning changes routing by replacing experts outside a device budget with eligible alternatives, leaving routes within budget unchanged. [PDF page 4](https://raw.githubusercontent.com/mlresearch/v267/main/assets/luo25f/luo25f.pdf#page=4)

## Reported evidence

On a single node with PCIe-connected NVIDIA A6000 GPUs, Table 1 reports OLMoE prefill latency of 24.50 seconds for MegaBlocks, 15.93 seconds for Occult with basic placement and 12.53 seconds after rescheduling without pruning. Two-device pruning reduced latency to 9.22 seconds. The supplied prompt length is ambiguous, and the table omits the GPU count. [PDF page 2](https://raw.githubusercontent.com/mlresearch/v267/main/assets/luo25f/luo25f.pdf#page=2)

## Limits

Small-batch decoding showed limited acceleration. Equal expert counts per GPU also leave token workload imbalance unresolved, particularly when routing frequencies shift after profiling.

## What to test

Under a shifted workload, does unpruned Occult retain its latency advantage over MegaBlocks when measuring both all-to-all traffic and the busiest GPU's processing time?
