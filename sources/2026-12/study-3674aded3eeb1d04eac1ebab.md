---
id: "3674aded3eeb1d04eac1ebab"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/c217d123885341853cecbdd2be809983-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/c217d123885341853cecbdd2be809983-Paper-Conference.pdf"
sha256: "cb3cd64aba7a8cdecdc3b67d82ead330fe91451f2571e7ad6e0993a819e09a33"
pages: "28"
design_page: "4"
result_page: "27"
---

# KVLink: Accelerating Large Language Models via Efficient KV Cache Reuse

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/c217d123885341853cecbdd2be809983-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/c217d123885341853cecbdd2be809983-Paper-Conference.pdf)

## Bottleneck

Retrieval workloads repeatedly encode documents shared across queries because conventional cached states depend on preceding documents. Independent encoding permits reuse but introduces positional mismatches and removes attention between documents, reducing answer accuracy.

## Mechanism

KVLink encodes each document with local causal attention and rotary positions, storing unrotated keys and their corresponding values. After retrieval, it concatenates caches and rotates keys according to their new global positions. The model and link tokens are fine-tuned together. At inference, KVLink computes the link tokens after loading the documents. A custom mask lets each link see its own document and preceding documents and links while hiding later documents. This preserves the training attention pattern despite the reordered computation. [PDF page 4](https://papers.nips.cc/paper_files/paper/2025/file/c217d123885341853cecbdd2be809983-Paper-Conference.pdf#page=4)

## Reported evidence

Figure 3 reports 85%–96% lower time to first token than standard full-context decoding across ten cached documents of 100–500 tokens each, including host-to-GPU transfers. Appendix A.7 identifies a 96% reduction at 5,000 tokens with Llama-3.1-8B on an 80 GB A100. In Table 1, that model with five links per document scored 40.8% on MuSiQue versus 38.7% for BlockAttention and 46.5% for the fine-tuned full-context model. [PDF page 27](https://papers.nips.cc/paper_files/paper/2025/file/c217d123885341853cecbdd2be809983-Paper-Conference.pdf#page=27)

## Limits

Timing assumes caches already reside in host memory. A 1,000-token document requires roughly 131 MB of cache for Llama3-8B, making cache misses a deployment concern.

## What to test

Under a fixed host memory budget, what cache hit rate preserves KVLink’s first-token latency advantage over full prefill?
