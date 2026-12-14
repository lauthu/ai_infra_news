---
id: "1ad5c08c9c5af9ed03015f02"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/7c799b09cc40973ceaa47da50131dc63-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/7c799b09cc40973ceaa47da50131dc63-Paper-Conference.pdf"
sha256: "a1c23568a4c830104af2619778a0db05843c68b3c6546532bcd910d406c55027"
pages: "25"
design_page: "6"
result_page: "9"
---

# Spotlight Attention: Towards Efficient LLM Generation via Non-linear Hashing-based KV Cache Retrieval

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/7c799b09cc40973ceaa47da50131dc63-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/7c799b09cc40973ceaa47da50131dc63-Paper-Conference.pdf)

## Bottleneck

Long-context decoding repeatedly reads a growing key-value cache. Permanent eviction can discard facts needed later, while random linear hashes struggle to distinguish queries and keys concentrated in two nearly orthogonal cones.

## Mechanism

Spotlight freezes the language model and trains a two-layer network for each attention head. Full attention identifies the top 2% of keys during training. A Bradley-Terry loss rewards ranking these keys above the remainder while ignoring order within either set. A smooth sign function allows gradients to flow during training. At inference, GPU kernels pack binary outputs into 128-bit codes and count matching bits. The model gathers the highest-scoring entries for attention, keeping skipped entries available for subsequent queries. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/7c799b09cc40973ceaa47da50131dc63-Paper-Conference.pdf#page=6)

## Reported evidence

Table 5 reports Qwen2.5-7B perplexity of 9.930 with 2% retrieval versus 11.112 with vanilla attention on 100 PG19 samples capped at 8K tokens. Hardware for this comparison is unspecified. Separate efficiency tests on eight A100 GPUs report up to 3× vanilla decoding throughput at both 32K and 128K tokens for Qwen2.5-7B. [PDF page 9](https://papers.nips.cc/paper_files/paper/2025/file/7c799b09cc40973ceaa47da50131dc63-Paper-Conference.pdf#page=9)

## Limits

Throughput measurements covered eight generated tokens per run. The 2M-token stress test repeated one passage and disregarded output quality. Retaining every entry also leaves cache capacity a constraint.

## What to test

On unrepeated 128K-token documents, can Spotlight sustain its speedup through 1,024 generated tokens while matching full attention on facts needed late?
