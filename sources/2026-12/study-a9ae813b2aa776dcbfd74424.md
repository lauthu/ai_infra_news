---
id: "a9ae813b2aa776dcbfd74424"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/fb74b63d225f846e6032bf3e3ab0f4ec-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/fb74b63d225f846e6032bf3e3ab0f4ec-Paper-Conference.pdf"
sha256: "390f4eec92eee1dab33456af3f331d5e7c3a1e2e982bc9702125dab76eb54053"
pages: "22"
design_page: "6"
result_page: "14"
---

# SmartCache: Context-aware Semantic Cache for Efficient Multi-turn LLM Inference

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/fb74b63d225f846e6032bf3e3ab0f4ec-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/fb74b63d225f846e6032bf3e3ab0f4ec-Paper-Conference.pdf)

## Bottleneck

Multi-turn conversations duplicate inference and attention state when users paraphrase earlier questions. Exact prefix caching misses these opportunities, while flat semantic lookup can return answers from incompatible histories and leave subsequent turns without reusable model state.

## Mechanism

SmartCache organizes conversational turns into trees. It searches the current node’s children for a semantic match, then searches tree roots after a local miss. A hit returns the cached answer and advances the session. Session tables map logical tokens to semantic contexts, whose block tables reference shared physical KV blocks. If both searches fail, attention to historical tokens during prefill determines whether to continue the existing conversation or restart generation without history. Tree depth and active session counts guide eviction, while recent branch popularity guides prefetching. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/fb74b63d225f846e6032bf3e3ab0f4ec-Paper-Conference.pdf#page=6)

## Reported evidence

On CoQA with Qwen2.5-32B-Instruct and one 80 GB A100, Table 4 reports 69.4 ms to first token, 71.4 GB of KV cache and 50.2 F1 for SmartCache. GPTCache recorded 94.1 ms, 98.3 GB and 34.3 F1. PrefixCache recorded 182.5 ms, 171.8 GB and 54.8 F1. [PDF page 14](https://papers.nips.cc/paper_files/paper/2025/file/fb74b63d225f846e6032bf3e3ab0f4ec-Paper-Conference.pdf#page=14)

## Limits

The evaluation assigns two similar sessions to each original passage, favoring reuse. The paper leaves unclear how reported cache volumes exceeding GPU capacity relate to peak device memory consumption.

## What to test

When identical follow-up questions refer to different entities, how often does global fallback return an incorrect cached answer before the attention check runs?
