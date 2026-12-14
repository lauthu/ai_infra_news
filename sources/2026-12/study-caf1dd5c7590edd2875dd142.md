---
id: "caf1dd5c7590edd2875dd142"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/e2eeb89acc98e8e506d719e330cbc43a-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/e2eeb89acc98e8e506d719e330cbc43a-Paper-Conference.pdf"
sha256: "1ac18afb777dc8a2c6ff8d1ab80fd2db695d17f6373e8b34809bbbf428fe03be"
pages: "16"
design_page: "6"
result_page: "9"
---

# AdaBlock-dLLM: Semantic-Aware Diffusion LLM Inference via Adaptive Block Size

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/e2eeb89acc98e8e506d719e330cbc43a-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/e2eeb89acc98e8e506d719e330cbc43a-Paper-Conference.pdf)

## Bottleneck

Fixed blocks in diffusion language model inference delay confident predictions beyond the current boundary while forcing uncertain predictions inside it. Errors propagate because subsequent blocks depend on completed predecessors. Reusing key and value tensors that change during denoising adds approximation error.

## Mechanism

Before sampling each block, AdaBlock-dLLM searches the denoiser’s predictions for the most confident delimiter. The search window spans one quarter of the generated length, rounded down, with a minimum of one position and a cap at the remaining generation budget. For LLaDA, a predicted newline with confidence of at least 0.3 ends the block inclusively. If none qualifies, the scheduler uses the default length clipped to the remaining budget. The sampler unmasks the most confident position and all others reaching 0.9, repeating until the block is complete. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/e2eeb89acc98e8e506d719e330cbc43a-Paper-Conference.pdf#page=6)

## Reported evidence

On NVIDIA H100 GPUs, Table 3 reports 80.7% accuracy versus 75.4% for fixed-block Fast-dLLM with DualCache on five-shot GSM8K using LLaDA-8B-Instruct, a 512-token budget and a default block size of 64. The gain was 5.3 percentage points. Exact cached throughput for this comparison is unavailable. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/e2eeb89acc98e8e506d719e330cbc43a-Paper-Conference.pdf#page=9)

## Limits

Delimiter confidence depends on the model and output format. On MATH, Table 1 shows accuracy falling from 36.0% to 35.6% under the same cached configuration.

## What to test

At matched cached throughput, does delimiter-based scheduling outperform random boundaries drawn from the same block-length distribution?
