---
id: "455eb22ca8be9ec93aa41718"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3803570"
coverage: "paper"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "Public manuscript from an author or institutional website"
evidence_url: "https://chenwenyan.github.io/assets/pdf/eLLM-eurosys26.pdf"
sha256: "07b66e0eb0e59f9452ef75c2f860469583f3557668810e7e5b11e6552ce5f32b"
pages: "16"
design_page: "8"
result_page: "10"
---

# High Throughput and Low Latency LLM Serving via Adaptive KV Caching

[EuroSys 2026](https://doi.org/10.1145/3767295.3803570) · [Public manuscript from an author or institutional website](https://chenwenyan.github.io/assets/pdf/eLLM-eurosys26.pdf)

## Bottleneck

Restoring preempted requests faster still leaves every active sequence’s full key and value history in GPU memory during decoding. Long generations can exhaust memory while compute units sit idle, yet rebuilding too much history increases per-token latency.

## Mechanism

Each iteration, eLLM chooses a batch size and uncached token fraction using sequence lengths, waiting times and memory constraints. It retains newer tokens and maps cache blocks by token and layer group. Before attention runs, it joins restored prefix states with the resident suffix so the full history remains available. It batches recomputation across requests and overlaps it with host transfers for other layers. A fused kernel decodes the current layer while rebuilding prefix states for the next. To limit idle time, eLLM compares six layer configurations for the closest match between transfer and recomputation times, then feeds the resulting buffer requirements back into batching. [PDF page 8](https://chenwenyan.github.io/assets/pdf/eLLM-eurosys26.pdf#page=8)

## Reported evidence

Figure 10 reports that Llama2-13B on one 80 GB A100 serving ShareGPT at an average of 50 requests/s delivered 1.91× the output token throughput of the authors’ HCache implementation. Compliance with the 50 ms per-token target reached 97.3% versus 92.8% for HCache. [PDF page 10](https://chenwenyan.github.io/assets/pdf/eLLM-eurosys26.pdf#page=10)

## Limits

Fusion needs temporary storage for upcoming layers. In the isolated fusion experiment, that extra memory delayed some prefills and increased first-token latency.

## What to test

Under bursts of long prompts, does fusion improve throughput over unfused eLLM when both must meet identical first-token and per-token latency targets?
