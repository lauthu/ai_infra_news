---
id: "4a1eeb0c71ea6331910bc5db"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/chen25s.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/chen25s/chen25s.pdf"
sha256: "ff39e9a605d8a90bf0fa7fb7db3f0ad2699d2443834839e6a01b48105f7e2098"
pages: "15"
design_page: "4"
result_page: "5"
---

# RAPID: Long-Context Inference with Retrieval-Augmented Speculative Decoding

[ICML 2025](https://proceedings.mlr.press/v267/chen25s.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/chen25s/chen25s.pdf)

## Bottleneck

Long-document generation makes speculative decoding less effective because both models repeatedly read large key-value caches. A smaller drafter loses much of its speed advantage, while conventional verification can reject useful proposals from a stronger drafter.

## Mechanism

RAPID retrieves query-relevant 512-token chunks using embedding similarity. A drafter of equal or greater size proposes ten tokens from this shorter context while the target retains the full document. For target probabilities p and draft probabilities q, RAPID shifts target logits by ηT(q − p), where η controls transfer strength and T is temperature. It restores original probabilities in the low-probability tail, verifies proposals against the shifted distribution and samples from an adjusted residual after rejection. [PDF page 4](https://raw.githubusercontent.com/mlresearch/v267/main/assets/chen25s/chen25s.pdf#page=4)

## Reported evidence

Table 1 reports that LLaMA-3.1-8B self-speculation on one 80 GB A800 achieved 2.10× the decoding throughput of direct long-context generation on LongBench v2 Long with 120K-token inputs and chain-of-thought prompting. Naive speculation reached 1.63×. Prefill took 26.37 seconds versus 25.89 seconds for direct generation. End-to-end speedup is unreported. [PDF page 5](https://raw.githubusercontent.com/mlresearch/v267/main/assets/chen25s/chen25s.pdf#page=5)

## Limits

Appendix B overlooks cases where both draft and shifted probabilities exceed the original target probability. Accepted mass then already exceeds the target mass, and clipping the negative residual cannot restore the claimed distribution.

## What to test

For a fixed long prompt, do empirical next-token frequencies match direct target sampling when retrieval strongly favors tokens the target disfavors?
