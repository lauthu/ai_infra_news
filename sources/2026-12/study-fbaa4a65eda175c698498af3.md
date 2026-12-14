---
id: "fbaa4a65eda175c698498af3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=tkiZQlL04w"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/2a98af4fea6a24b73af7b588ca95f755-Paper-Conference.pdf"
sha256: "a4106b6aaab44e2df480ddb293cc45beefc250d093f762a21a844d9b0224aec3"
pages: "15"
design_page: "6"
result_page: "9"
---

# RazorAttention: Efficient KV Cache Compression Through Retrieval Heads

[ICLR 2025](https://openreview.net/forum?id=tkiZQlL04w) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/2a98af4fea6a24b73af7b588ca95f755-Paper-Conference.pdf)

## Bottleneck

Long-context inference consumes increasing memory for cached keys and values. Evicting tokens according to their importance to an earlier query can permanently remove distant facts needed when a later question changes the subject.

## Mechanism

For models with rotary position encoding, RazorAttention repeats a random token sequence four times and scores every head on attention to earlier matching tokens and their continuations. Table 2 on page 6 specifies full-cache protection for the top 14% of all heads by induction score and the top 1% by echo score. Other heads retain four initial tokens and a recent window covering 4,000 tokens or one fifth of the sequence, whichever is larger. A single pair of mean keys and values represents discarded entries, with its attention contribution weighted by their count. When multiple query heads share a cache, one qualifying head protects the entire group. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2025/file/2a98af4fea6a24b73af7b588ca95f755-Paper-Conference.pdf#page=6)

## Reported evidence

Table 4 reports 86.59% accuracy on Needle in a Haystack for Qwen1.5-7B-Chat with default head protection versus 87.05% for the uncompressed baseline. Reducing induction protection to 5% while retaining 1% echo protection lowered accuracy to 69.54%. The reported evaluation hardware was a 24 GB RTX 4090. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2025/file/2a98af4fea6a24b73af7b588ca95f755-Paper-Conference.pdf#page=9)

## Limits

Averaging discarded entries cannot preserve their individual attention weights. The 1024K retrieval experiment doubled both protected head fractions, limiting extrapolation from the default compression setting.

## What to test

Across successive questions targeting unrelated distant facts in one compressed document, how often does retrieval accuracy match the full cache without repeating prefill?
