---
id: "8c4be4abc67012a984c2eb5c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=vo9t20wsmd"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/6f43166f50f26e8d8f3edc5545b0749f-Paper-Conference.pdf"
sha256: "306aa026fb02978795688a0e50a03ee599201b0249ce914db75499ec67139307"
pages: "39"
design_page: "7"
result_page: "9"
---

# Faster Cascades via Speculative Decoding

[ICLR 2025](https://openreview.net/forum?id=vo9t20wsmd) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/6f43166f50f26e8d8f3edc5545b0749f-Paper-Conference.pdf)

## Bottleneck

A sequential token cascade incurs a separate large-model pass whenever it defers. Standard speculative decoding verifies several tokens together, but preserving the large model’s distribution can discard better predictions from the smaller model. Translation and summarization workloads could benefit from combining selective deferral with parallel verification.

## Mechanism

The smaller model drafts a block autoregressively. The larger model scores every draft prefix in parallel, making both distributions available at each position. SpecCascade’s OPT rule estimates the reduction in prediction error from the difference between the models’ maximum token probabilities. It defers when that improvement exceeds a tunable penalty multiplied by their total variation distance. This distance equals the rejection probability upon deferral. Keeping the draft distribution guarantees acceptance. At the first rejection, the sampler draws a replacement from the normalized positive difference between verifier and draft probabilities and discards subsequent drafts. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2025/file/6f43166f50f26e8d8f3edc5545b0749f-Paper-Conference.pdf#page=7)

## Reported evidence

Table 2 reports a 2.61× decoding speedup over T5-XL alone for OPT versus 2.17× for lossy speculative decoding at matching T5-XL BLEU on WMT English-to-German translation. Both used T5-small as drafter, a TPU v4, batch size one, temperature 1 and five-token drafts. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2025/file/6f43166f50f26e8d8f3edc5545b0749f-Paper-Conference.pdf#page=9)

## Limits

Poor calibration can distort the estimated benefit of deferral. Scoring every block also consumes more total compute than sequential cascading.

## What to test

At matched BLEU, does OPT sustain higher translation throughput than lossy speculative decoding under concurrent requests?
