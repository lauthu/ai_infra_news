---
id: "ebd699bda552ee3e2e320f43"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=eNbA8Fqir4"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/1abed6ee581b9ceb4e2ddf37822c7fcb-Paper-Conference.pdf"
sha256: "b3f592a253e8e98450d85a6dee9f7a82e1c8cdc5fad91c19b46de8a68e6f29b8"
pages: "53"
design_page: "6"
result_page: "8"
---

# DataMan: Data Manager for Pre-training Large Language Models

[ICLR 2025](https://openreview.net/forum?id=eNbA8Fqir4) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/1abed6ee581b9ceb4e2ddf37822c7fcb-Paper-Conference.pdf)

## Bottleneck

Selecting a fixed pretraining budget from hundreds of billions of tokens requires identifying useful documents while preserving source and domain diversity. Exhaustive pairwise ranking is expensive, and perplexity alone poorly predicts downstream performance.

## Mechanism

The authors examine documents in the highest and lowest 2% of perplexity to derive 13 quality criteria and a composite Overall Score. They fine-tune Qwen2-1.5B on teacher-generated annotations to predict five-level ratings and one of 15 domains independently for each document. DataMan annotates 447 billion SlimPajama tokens. Individual criteria guide sampling without replacement across sources and domains. For the composite criterion, uniform sampling within a fixed score level avoids ranking documents with identical ratings. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2025/file/1abed6ee581b9ceb4e2ddf37822c7fcb-Paper-Conference.pdf#page=6)

## Reported evidence

Table 1 compares Sheared-Llama-1.3B models trained from scratch on 30 billion tokens using 32 NVIDIA A800 GPUs each. Selecting Overall Score 5 achieved a ten-task in-context learning average of 49.1 points against 46.7 for Qurating Educational Value at temperature 2.0. Test perplexity improved from 10.72 to 10.50. Uniform sampling with 45 billion tokens scored 46.8 but achieved lower perplexity of 10.14. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2025/file/1abed6ee581b9ceb4e2ddf37822c7fcb-Paper-Conference.pdf#page=8)

## Limits

Table 11 lists enough score-1 documents for approximately 3.77 billion tokens. The paper leaves unexplained how the corresponding 30-billion-token experiment handled this shortfall, complicating interpretation of the quality ranking.

## What to test

On another corpus, does score-5 selection still outperform uniform sampling when annotation and pretraining share the same total GPU-hour budget?
