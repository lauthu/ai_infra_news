---
id: "f3868067c6a5cb6abc2792de"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/b06dbe97e29ba06bdfdb6949191d2591-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/b06dbe97e29ba06bdfdb6949191d2591-Paper-Conference.pdf"
sha256: "44cc797335750b50f4494a043b225d0b007003b629d76f20e217b4dbc924dd7f"
pages: "34"
design_page: "7"
result_page: "9"
---

# Overcoming Joint Intractability with Lossless Hierarchical Speculative Decoding

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/b06dbe97e29ba06bdfdb6949191d2591-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/b06dbe97e29ba06bdfdb6949191d2591-Paper-Conference.pdf)

## Bottleneck

Tokenwise verification can discard a plausible draft after one early rejection. Direct joint resampling would require probabilities for continuations the target model never evaluated.

## Mechanism

Hierarchical Speculative Decoding divides each target-to-draft prefix probability ratio by the largest earlier ratio, with the denominator floored at one. For each draft prefix, it totals missing and excess probability mass across possible next tokens. Positive child imbalances sum to the parent’s deficit, allowing earlier levels to cover local shortfalls. The verifier tests the full draft using its capped ratio, then scans backward using the ratio of deficit to excess. It keeps the longest accepted prefix and samples one correction proportional to the capped deficits. Full acceptance yields a bonus target token. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/b06dbe97e29ba06bdfdb6949191d2591-Paper-Conference.pdf#page=7)

## Reported evidence

On HumanEval with an 8-bit Qwen2.5-0.5B drafter and 32B target at temperature 1 on one 96 GB NVIDIA H20, Table 1 reports 50.88 tokens/s versus 48.15 for Blockwise and 45.68 for Tokenwise. Relative to Tokenwise, tokens per target call rose 12.3%, from 4.89 to 5.49, while decoding speed rose 11.4%. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/b06dbe97e29ba06bdfdb6949191d2591-Paper-Conference.pdf#page=9)

## Limits

Equation 19 caps the final acceptance ratio, while Listing 2 appears to use the raw cumulative product. The separate EAGLE-3 experiment forces first-token acceptance and attributes its speedup to removing explicit verification loops.

## What to test

For two-token drafts whose prefix ratio peaks above one and then falls, does Listing 2 reproduce the exact target probabilities under exhaustive enumeration?
