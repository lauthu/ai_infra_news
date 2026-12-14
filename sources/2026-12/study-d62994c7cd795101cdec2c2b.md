---
id: "d62994c7cd795101cdec2c2b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi26/presentation/li-xingyi"
coverage: "paper"
venue: "NSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | LLM Serving | GPU Kernel"
version: "NSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi26-li-xingyi.pdf"
sha256: "b84003bc14439fd5609356bc6daedbff6752718393877b07adfcb3c8d53f0dc3"
pages: "18"
design_page: "9"
result_page: "12"
---

# SwiftEP: Accelerating MoE Inference with Buffer Fusion and TMA Offloading

[NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/li-xingyi) · [NSDI 2026 proceedings PDF](https://www.usenix.org/system/files/nsdi26-li-xingyi.pdf)

## Bottleneck

During mixture-of-experts prefill, DeepEP copies scattered token fields between computation and communication buffers. These copies compete with concurrent computation for GPU multiprocessors, while register-intensive forwarding leaves NVLink bandwidth underused during all-to-all dispatch and combine.

## Mechanism

SwiftEP writes attention outputs directly into a preregistered network send buffer. Scatter-gather requests group discontinuous token fields, and separate queue pairs let channels transmit concurrently while others await address translation. Because routing changes dynamically, GPUs broadcast token counts within each server so forwarders can calculate nonoverlapping destinations in expert input buffers. Shared memory handles allow the Tensor Memory Accelerator to push tokens over NVLink. During combine, the forwarder reuses known addresses to pull expert outputs through shared memory and accumulate them locally. Dynamic allocation and alignment prevent limited shared memory from forcing repeated transfers for each reduction. [PDF page 9](https://www.usenix.org/system/files/nsdi26-li-xingyi.pdf#page=9)

## Reported evidence

Section 8.4 reports 21.2% higher average input tokens per second per GPU than DeepEP for DeepSeek-R1 in SGLang on 16 Hopper GPUs across two servers. ShareGPT batches of 32 averaged 1,024 input tokens per request, with FP8 dispatch, overlapping microbatches and one output token. [PDF page 12](https://www.usenix.org/system/files/nsdi26-li-xingyi.pdf#page=12)

## Limits

The one-token output isolates prefill. The exact Hopper model, absolute serving throughput and measured first-token latency are unavailable. Figure 16 shows that send-buffer fusion alone can reduce bandwidth by up to 85%.

## What to test

Under skewed expert routing and mixed prompt and generation lengths, does SwiftEP reduce 99th-percentile time to first token at the same request rate as DeepEP?
