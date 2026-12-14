---
id: "e3fafeb6fdc61a59241ce9ca"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/428ceef2cd8a53add7213e04d1746479-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/428ceef2cd8a53add7213e04d1746479-Paper-Conference.pdf"
sha256: "99d1901195cdb660a8a03f22e95b72c835a7353974fe3451ceee287b383ca418"
pages: "21"
design_page: "4"
result_page: "21"
---

# FSA: An Alternative Efficient Implementation of Native Sparse Attention Kernel

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/428ceef2cd8a53add7213e04d1746479-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/428ceef2cd8a53add7213e04d1746479-Paper-Conference.pdf)

## Bottleneck

Native Sparse Attention batches query heads sharing a key and value head for one token. During long-context training and prefill, small head groups leave matrix tiles underfilled, wasting memory traffic and computation on padding in the selection kernel.

## Mechanism

Flash Sparse Attention (FSA) reverses the loop order. Each thread block loads one key and value block for one query head, gathers batches of tokens that selected it, and stops when the valid indices run out. Because a query spans multiple thread blocks, local maxima alone cannot normalize its output. A separate kernel precomputes softmax statistics. Another uses them to combine buffered partial outputs without atomic additions. The first block, which attracts every query, receives a separate buffer to avoid inflating all other allocations. [PDF page 4](https://proceedings.iclr.cc/paper_files/paper/2026/file/428ceef2cd8a53add7213e04d1746479-Paper-Conference.pdf#page=4)

## Reported evidence

For Llama-3-8B inference at 64K tokens with eight selected blocks of 128 tokens, Table 14 reports 12.00 s for FSA versus 13.72 s for vanilla NSA on one H20. With eight-way tensor parallelism, FSA took 2.16 s versus 2.12 s for NSA. The separate attention benchmark in Table 12 reports 33.75 versus 40.00 ms at that parallelism. [PDF page 21](https://proceedings.iclr.cc/paper_files/paper/2026/file/428ceef2cd8a53add7213e04d1746479-Paper-Conference.pdf#page=21)

## Limits

Timing variability is unavailable for the reversal. For larger head groups, online profiling can select the original NSA strategy.

## What to test

Does the end-to-end reversal persist across repeated eight-GPU runs that record which loop order the profiler selected?
