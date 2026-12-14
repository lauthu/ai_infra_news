---
id: "bd34f544558bebdc6d81bfdf"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=RUaMUu7vMX"
coverage: "paper"
venue: "MLSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "MLSys 2025 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2025/file/7c180af017258d239bac6248d1eb26ac-Paper-Conference.pdf"
sha256: "559e8bc4e371f58c0bd37274f5be5c3248e184dedf299e91101546993800623e"
pages: "16"
design_page: "5"
result_page: "9"
---

# Marconi: Prefix Caching for the Era of Hybrid LLMs

[MLSys 2025](https://openreview.net/forum?id=RUaMUu7vMX) · [MLSys 2025 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2025/file/7c180af017258d239bac6248d1eb26ac-Paper-Conference.pdf)

## Bottleneck

Hybrid language models need attention keys and values for every prefix token and a recurrent state matching the exact prefix boundary. In-place updates erase earlier states. Frequent checkpoints cover more possible conversation branches but can evict the few states that subsequent requests actually reuse.

## Mechanism

Marconi tentatively inserts each prompt into a radix tree before prefill. A new branch triggers a recurrent checkpoint for the shared prefix. Marconi also saves the final decoded state so the next conversation turn can resume immediately. Eviction combines recency with estimated computation saved per byte. When removing a node with one child, Marconi discards its recurrent state and transfers its keys and values to the child, preserving the longer prefix. [PDF page 5](https://proceedings.mlsys.org/paper_files/paper/2025/file/7c180af017258d239bac6248d1eb26ac-Paper-Conference.pdf#page=5)

## Reported evidence

On one SWE-Bench trace, Section 5.3 reports a token hit rate of 32.7% versus 16.4% for SGLang+, which uses identical admission and recency-based eviction. With Jamba-1.5-Mini on four 40 GB A100s, Marconi reduced 95th-percentile time to first token by 22.0% (274.9 ms) against SGLang+. Fifth-percentile latency increased by 2.1 ms. The trace's cache capacity is unspecified. [PDF page 9](https://proceedings.mlsys.org/paper_files/paper/2025/file/7c180af017258d239bac6248d1eb26ac-Paper-Conference.pdf#page=9)

## Limits

A shared input branch discovered on its second occurrence only yields checkpoint reuse from its third occurrence onward.

## What to test

At equal cache capacity, does Marconi still beat vLLM+ on tail latency when most shared prompt branches occur exactly twice?
