---
id: "e81f5ef8fa636d6b30929c5e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/atc25/presentation/li-suyi-toppings"
coverage: "paper"
venue: "USENIX ATC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "USENIX ATC 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/atc25-li-suyi-toppings.pdf"
sha256: "8841f3e7451aa969a246e0321f30ff781d12b1f6e4b028e84f1e80b55948eab9"
pages: "18"
design_page: "7"
result_page: "12"
---

# Toppings: CPU-Assisted, Rank-Aware Adapter Serving for LLM Inference

[USENIX ATC 2025](https://www.usenix.org/conference/atc25/presentation/li-suyi-toppings) · [USENIX ATC 2025 proceedings PDF](https://www.usenix.org/system/files/atc25-li-suyi-toppings.pdf)

## Bottleneck

Loading adapters on demand delays the first token of new requests and repeatedly interrupts decoding for the entire continuous batch. Keeping every adapter resident consumes scarce GPU memory. Mixing adapter ranks also makes decoding latency sensitive to request placement.

## Mechanism

Toppings keeps the base model on the GPU and starts prefill on a cache miss. The CPU computes the first group of adapter layers while the next group loads onto the GPU. Both projections share the same input, allowing the GPU to compute the base projection independently before adding the adapter output. A CUDA operator signals CPU workers after copying their input. Subsequent layers use the GPU whenever their weights have arrived and fall back to the CPU otherwise. The scheduler estimates decoding cost from batch size times maximum rank for padded kernels and summed ranks for unpadded kernels, penalizing predicted latency violations. [PDF page 7](https://www.usenix.org/system/files/atc25-li-suyi-toppings.pdf#page=7)

## Reported evidence

Figure 14, setup S3, used Llama2-7B on one NVIDIA A100 with 200 rank-64 adapters, LMSYS request lengths and nine requests per second. Average end-to-end latency exceeded the ideal CACHED baseline by 7% for Toppings, 81% for S-LoRA and 57% for dLoRA. [PDF page 12](https://www.usenix.org/system/files/atc25-li-suyi-toppings.pdf#page=12)

## Limits

S3 used homogeneous ranks and cannot establish scheduling gains. Toppings averaged 46% CPU utilization against 4% for S-LoRA.

## What to test

How much first-token and decoding latency advantage survives when competing workloads consume the available CPU cores?
