---
id: "3be474ff65389ec8ead4b31e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/shin25e.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/shin25e/shin25e.pdf"
sha256: "907b0b9b2b64893f860b184172ab57dfa77cdf1c1f4b2a322c5a63ff74dfd7b7"
pages: "23"
design_page: "5"
result_page: "8"
---

# OrthoRank: Token Selection via Sink Token Orthogonality for Efficient LLM inference

[ICML 2025](https://proceedings.mlr.press/v267/shin25e.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/shin25e/shin25e.pdf)

## Bottleneck

Layer pruning skips the same computation for every token during inference, although a token can provide useful context without needing its own state updated. Selecting tokens through attention scores incurs the cost of computing those scores for every token.

## Mechanism

OrthoRank uses WikiText-2 calibration to choose layers for partial updates. After attention sinks emerge, the first token's normalized hidden state remains relatively stable across layers. Assuming similar norms among other tokens, small absolute inner products with this sink identify nearly orthogonal states whose cosine similarity is most sensitive to change. At 20% effective sparsity, OrthoRank updates 33% of tokens in 30% of layers. It excludes the sink from selection. Skipped tokens retain their previous states and still supply keys and values to selected queries. During generation, each new token is ranked against accumulated context. [PDF page 5](https://raw.githubusercontent.com/mlresearch/v267/main/assets/shin25e/shin25e.pdf#page=5)

## Reported evidence

At 20% sparsity, Table 6 reports throughput multipliers of 1.18× for OrthoRank and 0.71× for attention-based selection. Throughput testing used one A6000 GPU with batches of 32 prompts of 2,048 tokens. For Llama-2-13B, mean zero-shot accuracy was 66.99% versus 63.33%, respectively. [PDF page 8](https://raw.githubusercontent.com/mlresearch/v267/main/assets/shin25e/shin25e.pdf#page=8)

## Limits

Several motivating similarity plots use just 101 WikiText tokens with newlines removed. Delimiters can introduce additional sinks, weakening the rationale for relying exclusively on the first token.

## What to test

At matched decoding throughput, does OrthoRank retain its accuracy advantage over SLEB on code completion prompts containing frequent newlines?
