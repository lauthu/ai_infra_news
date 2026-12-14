---
id: "4eb32cfe5f2ae0fbbad672f2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/behnam25a.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/behnam25a/behnam25a.pdf"
sha256: "00bae59c63774ca6bd7bd06c5f9f3976dd8a7282ad46ca6f509f7387d4f34ca7"
pages: "35"
design_page: "4"
result_page: "9"
---

# RocketKV: Accelerating Long-Context LLM Inference via Two-Stage KV Cache Compression

[ICML 2025](https://proceedings.mlr.press/v267/behnam25a.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/behnam25a/behnam25a.pdf)

## Bottleneck

Long-context decoding repeatedly reads a growing key-value cache. Permanent eviction saves storage but can discard tokens needed later. Dynamic selection retains the full cache and consumes bandwidth predicting which entries to fetch.

## Mechanism

After dense prefill, RocketKV uses SnapKV to pool attention scores from the prompt’s final window and retain relevant token neighborhoods jointly across heads sharing keys. Higher compression targets shift more work toward permanent eviction. At each decoding step, RocketKV ranks pages using the largest query components by magnitude, choosing key maxima for positive components and minima for negative ones. Sparse attention fetches the original keys and values at selected positions. The traffic budget includes both estimation and retrieval. RocketKV-MT retains the full history and repeats filtering each turn to recover previously irrelevant tokens. [PDF page 4](https://raw.githubusercontent.com/mlresearch/v267/main/assets/behnam25a/behnam25a.pdf#page=4)

## Reported evidence

For Llama3.1-8B-Instruct in FP16 at batch size one, Figure 7 reports end-to-end decoding speedups over Full-KV of up to 3.7× on A100 and 3.3× on H100, with up to 32.6% peak memory savings. The text does not identify the exact settings producing each maximum. [PDF page 9](https://raw.githubusercontent.com/mlresearch/v267/main/assets/behnam25a/behnam25a.pdf#page=9)

## Limits

At a 1,024-token budget per group, Table 4 reports average multi-turn SCBench scores of 26.6 for RocketKV and 44.3 for RocketKV-MT against 49.9 for Full-KV. The multi-turn variant sacrifices storage savings.

## What to test

Under a fixed GPU memory budget, which variant sustains more concurrent chats while preserving accuracy on questions about earlier turns?
