---
id: "6558fad0efd640e5dcf9cac2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/atc25/presentation/he-yongjun"
coverage: "paper"
venue: "USENIX ATC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Distributed Training"
version: "USENIX ATC 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/atc25-he-yongjun.pdf"
sha256: "618738ea5d4df772873c2f720d9b3b66aad85e1c31b5beeaf7bbfeed7235f748"
pages: "18"
design_page: "8"
result_page: "12"
---

# Resource Multiplexing in Tuning and Serving Large Language Models

[USENIX ATC 2025](https://www.usenix.org/conference/atc25/presentation/he-yongjun) · [USENIX ATC 2025 proceedings PDF](https://www.usenix.org/system/files/atc25-he-yongjun.pdf)

## Bottleneck

Memory-bound decoding leaves GPU compute idle, but an uninterrupted adapter fine-tuning step can delay new prompts beyond their first-token deadline. Fixed GPU partitions limit interference during bursts while wasting capacity when inference demand falls.

## Mechanism

LLMStation shares frozen base weights between inference and LoRA tuning. Before each decoding iteration, its planner uses measured or predicted latencies to select how many tuning layers fit the latency and memory budgets. During forward execution, it batches tuning and decoding inputs for shared projections, separates them for attention and combines them again for subsequent projections. During backpropagation, a coroutine executes the allotted layers alongside decoding, yields control and resumes under the next iteration's budget. Prefill generally suspends tuning, although short prompts can share execution. [PDF page 8](https://www.usenix.org/system/files/atc25-he-yongjun.pdf#page=8)

## Reported evidence

In Figure 13 (left), LLMStation achieved up to 1.74× the fine-tuning throughput of chunked training and up to 2.98× that of FineInfer. The experiment varied access to eight rank-32 LoRA adapters on Llama-3.1-8B using two RTX 3090 GPUs and a BurstGPT trace averaging 0.88 requests/s. The text does not identify which access distribution produced each maximum. [PDF page 12](https://www.usenix.org/system/files/atc25-he-yongjun.pdf#page=12)

## Limits

With uniform access to all eight adapters, inference alone violated the 99th-percentile first-token target. Every system consequently delivered zero fine-tuning throughput within the latency constraints.

## What to test

As adapter access becomes less skewed, how many training samples per second can LLMStation sustain while keeping 99th-percentile first-token and per-token latencies within 500 and 50 ms?
