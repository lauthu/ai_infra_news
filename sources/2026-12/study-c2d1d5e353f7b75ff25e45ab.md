---
id: "c2d1d5e353f7b75ff25e45ab"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/c8a0832712ffb29e0786d4776d824a79-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/c8a0832712ffb29e0786d4776d824a79-Paper-Conference.pdf"
sha256: "6f0c92964683891e9f96a88ea0946e2594238c52be0fce4fb488af9add26d96a"
pages: "25"
design_page: "3"
result_page: "5"
---

# URLs Help, Topics Guide: Understanding Metadata Utility in LLM Training

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/c8a0832712ffb29e0786d4776d824a79-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/c8a0832712ffb29e0786d4776d824a79-Paper-Conference.pdf)

## Bottleneck

Document metadata consumes sequence space during language model pretraining. Its value depends on whether it reduces the training tokens needed for downstream accuracy when prompts omit metadata, or provides useful control over generation.

## Mechanism

Each sequence receives a delimited metadata prefix, repeated on every chunk of a split document. The model attends to the prefix while computing loss exclusively on document text. Interleaving 10% empty prefixes throughout training lets intermediate checkpoints handle missing metadata. During generation, the model computes logits with and without context, then adds a scaled difference between them to the unconditioned logits. Scaling above one amplifies the influence of the supplied metadata. [PDF page 3](https://papers.nips.cc/paper_files/paper/2025/file/c8a0832712ffb29e0786d4776d824a79-Paper-Conference.pdf#page=3)

## Reported evidence

For a 1.5-billion-parameter Llama model trained on FineWeb-Edu using 120 GB GH200 GPUs, Figure 4 reports that URL conditioning matched standard pretraining’s nine-task five-shot average with 60 billion versus 100 billion tokens. Elapsed time to that score is unavailable. At 100 billion tokens, five-shot accuracy averaged 47.8% versus 46.7% with empty metadata. Zero-shot averages were 46.9% versus 46.7% in Tables 1 and 2. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/c8a0832712ffb29e0786d4776d824a79-Paper-Conference.pdf#page=5)

## Limits

Adding quality scores to URLs reduced five-shot accuracy to 46.1%. The comparison between zero-shot and five-shot prompts also confounds prompt length with task information.

## What to test

At equal prompt lengths, does the URL advantage survive when unrelated text replaces task demonstrations?
