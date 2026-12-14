---
id: "b3b09ad7aa41ead4456155b1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi26/presentation/lou"
coverage: "paper"
venue: "NSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "NSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi26-lou.pdf"
sha256: "fd2508537ee44b0f80f325381d8e4afc7cfc0128e2d7f36cae3b01941790c5c3"
pages: "17"
design_page: "9"
result_page: "13"
---

# HydraServe: Minimizing Cold Start Latency for Serverless LLM Serving in Public Clouds

[NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/lou) · [NSDI 2026 proceedings PDF](https://www.usenix.org/system/files/nsdi26-lou.pdf)

## Bottleneck

Sporadic demand for serverless language models often leaves no cached weights or active replicas. Limited server bandwidth delays the first token, while distributing layers across shared GPUs can slow subsequent generation.

## Mechanism

HydraServe predicts first-token and per-token latency for pipelines of up to four workers. It checks whether adding a worker would jeopardize existing download deadlines. Each server fetches its assigned layers during container startup and streams complete tensors to the GPU while libraries load. Workers exchange intermediate activations to begin inference. When demand warrants only one replica, one worker loads the remaining layers in the background. The scheduler pauses new batches for existing requests, drains outstanding batches, gathers their key-value cache blocks by layer onto that worker and releases the others. [PDF page 9](https://www.usenix.org/system/files/nsdi26-lou.pdf#page=9)

## Reported evidence

Figure 15 reports a 2.6× reduction in mean cold-start time to first token versus serverless vLLM for Llama2-7B on 24 GB NVIDIA A10 GPUs in production, with arrivals modeled on the Microsoft Azure Function Trace. Section 8.5 omits absolute mean latency in seconds. [PDF page 13](https://www.usenix.org/system/files/nsdi26-lou.pdf#page=13)

## Limits

All evaluated models fit on one GPU, and testbed storage had ample network capacity. A shared storage bottleneck could substantially reduce the benefit of parallel downloads.

## What to test

With fixed aggregate storage bandwidth, how many simultaneous cold starts can HydraServe sustain before losing its first-token latency advantage over serverless vLLM?
