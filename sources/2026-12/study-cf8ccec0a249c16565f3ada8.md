---
id: "cf8ccec0a249c16565f3ada8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/554e056fe2b6d9fd27ffcd3367ae1267-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/554e056fe2b6d9fd27ffcd3367ae1267-Paper-Conference.pdf"
sha256: "ca94c05c3112e46c652a17682ffe13008cb5550785f5e0fe04b743ebb67df8ca"
pages: "23"
design_page: "8"
result_page: "4"
---

# Speculative Decoding: Performance or Illusion?

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/554e056fe2b6d9fd27ffcd3367ae1267-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/554e056fe2b6d9fd27ffcd3367ae1267-Paper-Conference.pdf)

## Bottleneck

Speculative decoding spends target-model computation verifying tokens that may subsequently be rejected. Larger serving batches leave less spare compute for this work. Average acceptance rates conceal substantial differences between output positions, requests and workloads, complicating the choice of drafting method.

## Mechanism

The study profiles drafting, verification, sampling and scheduling separately in vLLM. It replicates prompts to maintain steady batch sizes and measures generated tokens per second because output lengths vary even under greedy decoding. A separate probe proposes up to 20 tokens at each position, records accepted tokens plus one target token, then advances only one position. This preserves observations inside long accepted spans. A simulator replays these traces with an oracle that knows the accepted length in advance and can select whichever of n-gram or EAGLE-3 produces the longer span. [PDF page 8](https://proceedings.mlsys.org/paper_files/paper/2026/file/554e056fe2b6d9fd27ffcd3367ae1267-Paper-Conference.pdf#page=8)

## Reported evidence

On GSM8K with Llama3.1-8B-Instruct and one 80 GB H100, EAGLE's measured throughput advantage over standard vLLM decoding fell from 1.73× at batch size 1 to 1.21× at 128 (Figure 1a). Separately, Figure 8 estimates approximately 2.75× speedup for the n-gram oracle on InstructCoder at batch size 1, against approximately 2.1× for fixed five-token proposals. [PDF page 4](https://proceedings.mlsys.org/paper_files/paper/2026/file/554e056fe2b6d9fd27ffcd3367ae1267-Paper-Conference.pdf#page=4)

## Limits

Replicated prompts suppress variation in request lengths within batches. The combined oracle assumes perfect foresight and omits the cost of restoring EAGLE-3 cache state after switching methods.

## What to test

Can an online selector outperform the best fixed proposer on mixed chat and code-editing traffic after accounting for prediction and cache restoration costs?
