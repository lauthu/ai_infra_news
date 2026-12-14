---
id: "226ab52bca4f5e3b4742b2c3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/0907335ecf28faf15be54485dbcbe70e-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/0907335ecf28faf15be54485dbcbe70e-Paper-Conference.pdf"
sha256: "8c556091041c4bfe3e30cd60a2d0b27d8bc2249283cfc3dc84e41950012bc6a0"
pages: "37"
design_page: "5"
result_page: "33"
---

# KeyDiff: Key Similarity-Based KV Cache Eviction for Long-Context LLM Inference in Resource-Constrained Environments

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/0907335ecf28faf15be54485dbcbe70e-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/0907335ecf28faf15be54485dbcbe70e-Paper-Conference.pdf)

## Bottleneck

Long prompts can exhaust device memory before eviction begins. Processing smaller blocks bounds temporary storage, but attention scores from an early block can undervalue facts needed only by a later question. Each eviction changes the context available to subsequent blocks.

## Mechanism

KeyDiff appends each block to the surviving cache. On overflow, it retains pairs whose keys have the lowest cosine similarity to the mean key. Such distinctive keys tended to attract more attention. With a nonzero mean of normalized keys, this ranking reproduces the ordering by summed pairwise cosine similarity. Section 3.2 reports using unnormalized keys to compute the mean in practice. Scoring requires one comparison per key and no stored attention weights, allowing FlashAttention. An optional sliding window protects recent tokens for coding and reasoning. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/0907335ecf28faf15be54485dbcbe70e-Paper-Conference.pdf#page=5)

## Reported evidence

Table 14 reports that Llama-3.2-3B-Instruct on NVIDIA A100 80 GB GPUs with 128-token blocks and 2,048 cache entries averaged 35.09 LongBench points with KeyDiff versus 30.85 with SnapKV and 42.71 without eviction. Peak device memory is unreported for this comparison. [PDF page 33](https://papers.nips.cc/paper_files/paper/2025/file/0907335ecf28faf15be54485dbcbe70e-Paper-Conference.pdf#page=33)

## Limits

On RepoBench-P, KeyDiff scored 42.01 versus 55.91 for SnapKV. Reserving 20% of the cache for recent tokens raised KeyDiff to 53.58, showing the cost of relying on key geometry alone.

## What to test

Does the 20% window preserve both distant definitions and recent edits when completing code under the same cache budget?
