---
id: "d24ccc036d8151fa978af6fe"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/088bafc6da5f934cf9acbb361a71bfe5-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/088bafc6da5f934cf9acbb361a71bfe5-Paper-Conference.pdf"
sha256: "c0f95e47aaa4b485bce27480b3e88de693c46fe7fe749fe3c370632dadaecbf7"
pages: "44"
design_page: "6"
result_page: "37"
---

# List-Level Distribution Coupling with Applications to Speculative Decoding and Lossy Compression

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/088bafc6da5f934cf9acbb361a71bfe5-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/088bafc6da5f934cf9acbb361a71bfe5-Paper-Conference.pdf)

## Bottleneck

Multi-draft speculative decoding can reduce expensive target model calls, but recursive rejection can favor the first proposal. Dependence on drafter logits can also change outputs even when proposed tokens remain identical.

## Mechanism

Each draft selects the token minimizing an independent exponential draw divided by its draft probability. The target scores all draft prefixes in parallel. At each position, Gumbel-max list sampling takes each token’s minimum draw across surviving drafts, divides by its target probability and emits the token with the smallest ratio. The minima share a common exponential rate, preserving the target distribution. Removing mismatches keeps surviving drafts on the same prefix. If none survive, the emitted token closes the block. Verification depends on the draft sequences, context and shared randomness without consulting drafter logits. The compression application similarly coordinates multiple decoders using independent side information and a broadcast label. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/088bafc6da5f934cf9acbb361a71bfe5-Paper-Conference.pdf#page=6)

## Reported evidence

Table 4 evaluates Qwen2.5-0.5B drafting for Qwen2.5-7B on one RTX6000 Ada. With two five-token drafts at temperatures 0.5 and 1.0 and target temperature 2.0, GSM8K throughput improved 11.50% for list sampling and 0.06% for SpecInfer over single-draft speculative decoding at 52.00 tokens/s. Reversing draft order yielded 11.40% and 4.57%, respectively. [PDF page 37](https://papers.nips.cc/paper_files/paper/2025/file/088bafc6da5f934cf9acbb361a71bfe5-Paper-Conference.pdf#page=37)

## Limits

The original ordering produced a 0.37% slowdown against single-draft decoding on NaturalReasoning. Concurrent serving performance is unreported.

## What to test

At what request concurrency does the cost of generating and reducing shared random draws erase the throughput advantage?
