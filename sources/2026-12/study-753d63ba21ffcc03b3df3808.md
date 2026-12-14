---
id: "753d63ba21ffcc03b3df3808"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/750b0f9fccafad88e0da366315e03d1a-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/750b0f9fccafad88e0da366315e03d1a-Paper-Conference.pdf"
sha256: "1ec01588545282b22adc35a710b7ed437d954c9cf3bd326b8169d1e0c4a708f3"
pages: "23"
design_page: "6"
result_page: "23"
---

# Homogeneous Keys, Heterogeneous Values: Exploiting Local KV Cache Asymmetry for Long-Context LLMs

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/750b0f9fccafad88e0da366315e03d1a-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/750b0f9fccafad88e0da366315e03d1a-Paper-Conference.pdf)

## Bottleneck

Long-context generation requires progressively more cache storage and attention computation. Eviction can discard information needed by later queries. Merging neighboring keys and values identically risks losing information because neighboring tokens often receive similar attention weights despite having substantially different value representations.

## Mechanism

AsymKV periodically selects adjacent pairs with the lowest combined attention while preserving the initial 32 tokens. One backward pass supplies squared key gradients as diagonal curvature estimates. The method drops unstable first-order gradient terms and uses curvature to weight each coordinate of a shared replacement key. Once both keys are identical, their attention logits coincide. Summing their values preserves their contribution to the numerator. Adding their token counts and weighting the denominator by that count preserves normalization through repeated merges. The default configuration compresses each additional 512-token chunk back to a 2,048-token cache. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/750b0f9fccafad88e0da366315e03d1a-Paper-Conference.pdf#page=6)

## Reported evidence

Appendix D, Table 5 reports that Llama3-8B-Instruct on 80 GB NVIDIA A100 hardware with a 2,048-token compression limit averaged 42.32 LongBench points with AsymKV, versus 41.49 with PyramidKV and 41.36 with SnapKV. On multi-document questions, SnapKV scored 34.20, PyramidKV 34.02 and AsymKV 33.64. [PDF page 23](https://papers.nips.cc/paper_files/paper/2025/file/750b0f9fccafad88e0da366315e03d1a-Paper-Conference.pdf#page=23)

## Limits

The equivalence proof applies only after key replacement. A later query could distinguish the original keys. Each experimental configuration had one run, leaving variability unmeasured.

## What to test

At equal peak memory, can AsymKV outperform PyramidKV on retrieval questions that distinguish adjacent facts after repeated merges while meeting the same latency target?
