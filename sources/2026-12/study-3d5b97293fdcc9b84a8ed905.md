---
id: "3d5b97293fdcc9b84a8ed905"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/wu-haonan"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel | KV Cache"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-wu-haonan.pdf"
sha256: "3de3f0e770f0f33f425e8c42a805996bcc85de0ecf2102dbb92db554e0fec395"
pages: "20"
design_page: "9"
result_page: "10"
---

# StriaTrace: Efficient Tracing and Diagnosis for Online LLM Inference (Operational Systems)

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/wu-haonan) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-wu-haonan.pdf)

## Bottleneck

Sporadic stalls in online inference can violate token latency targets even when average performance is healthy. Variable batch sizes make fixed thresholds unreliable, and exhaustive CPU and GPU profiling can introduce substantial delays of its own.

## Mechanism

StriaTrace instruments synchronization boundaries and major execution phases in vLLM, samples Python stacks and records GPU kernel and memory transfer intervals. It learns each instance’s 99th-percentile step latency as a linear function of processed token count and periodically updates the fit. Normal steps retain aggregate metrics. Outliers retain detailed GPU traces for correlation with the dominant CPU span and sampled thread state. This can reveal cases where synchronous cache eviction blocks kernel launches and leaves the GPU idle. [PDF page 9](https://www.usenix.org/system/files/osdi26-wu-haonan.pdf#page=9)

## Reported evidence

Figure 9a evaluates disaggregated Qwen3-Coder-30B-Instruct-FP8 serving on eight NVIDIA H20-3e GPUs at eight requests per second. At concurrency eight, full StriaTrace increased median time per output token by 5.2% over uninstrumented vLLM, versus 34.3% for Nsight Systems and 83.6% for PyTorch Profiler. StriaTrace overhead fell to 0.6% at concurrency 256. Exact request lengths are unspecified. [PDF page 10](https://www.usenix.org/system/files/osdi26-wu-haonan.pdf#page=10)

## Limits

A service starting with CUDA Graphs disabled can learn degraded performance as normal. Approximately 7% of production alerts reflected natural workload variation.

## What to test

At matched token counts, how reliably can StriaTrace distinguish a blocked worker from legitimate expert routing imbalance?
