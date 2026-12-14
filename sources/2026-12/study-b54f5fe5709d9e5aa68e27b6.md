---
id: "b54f5fe5709d9e5aa68e27b6"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/caef5f5e658aa1f7565f063a2cd99726-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/caef5f5e658aa1f7565f063a2cd99726-Paper-Conference.pdf"
sha256: "71ca20f69437ab872ca621b59039ca1012cc4d99f89c6ac000f75746b0e9335d"
pages: "31"
design_page: "5"
result_page: "10"
---

# InfiniPot-V: Memory-Constrained KV Cache Compression for Streaming Video Understanding

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/caef5f5e658aa1f7565f063a2cd99726-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/caef5f5e658aa1f7565f063a2cd99726-Paper-Conference.pdf)

## Bottleneck

A streaming video assistant must retain visual evidence before it knows what users will ask. The cache grows linearly with incoming frames. Waiting until prefill finishes to compress it can exhaust device memory, while sampling fewer frames risks missing brief events.

## Mechanism

InfiniPot-V appends frame tokens until the cache reaches a fixed limit, then compresses it to a smaller target that leaves room for new frames. It preserves recent frames in full. For each older patch, it averages the cosine similarity of its key to keys at the same location in recent frames and prioritizes the least similar patches. It fills remaining slots using value vector norms, averaging scores over larger spatial neighborhoods in layers where norms vary little. The same selected indices retain matching keys and values. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/caef5f5e658aa1f7565f063a2cd99726-Paper-Conference.pdf#page=5)

## Reported evidence

In Table 6, Qwen-2.5-VL-3B processing 500 seconds of StreamingBench video on an NVIDIA Jetson AGX Orin used 10.7 GB of peak memory with InfiniPot-V versus 39.0 GB with Full KV. Generation throughput reached 9.1 versus 1.2 tokens per second. Full KV exhausted memory at 600 seconds. [PDF page 10](https://papers.nips.cc/paper_files/paper/2025/file/caef5f5e658aa1f7565f063a2cd99726-Paper-Conference.pdf#page=10)

## Limits

Streaming inference reassigns positions to stay within the model’s positional range, discarding original timing information. Table 6 omits answer accuracy and the cache budget for these runs.

## What to test

After repeated compression, how accurately can the model estimate elapsed time between two brief events compared with Full KV?
