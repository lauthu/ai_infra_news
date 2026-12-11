---
id: "kv-cache-io"
aliases: ["KV cache", "KV 缓存", "分层存储", "exposed load time"]
---

# Why does the GPU wait after a KV cache hit?

## Where to start

Imagine a request whose long prefix is already cached in host memory. While the GPU computes one layer, the system can load KV blocks for the next layers. Mark two events on a timeline: when the GPU is ready to start a layer, and when that layer's KV blocks arrive. If the blocks arrive later, the gap is the load time that computation could not hide. [BraidKV's explanation of layerwise loading](https://arxiv.org/html/2612.16196v1#S2)

## What should we measure alongside the hit rate?

December 11, 2026. BraidKV's experiments suggest recording the tier that served the hit, how much prefix KV had to move, how much suffix computation could overlap the transfer, and how much bandwidth was available. Record time to first token (TTFT) alongside these measurements. When comparing placement policies, match the hardware, model, and prefix and suffix length distributions. The source note gives the authors' observations from two agent workloads on H20 hardware. [BraidKV source note](../sources/2026-12/braidkv-v1.md) · [Experimental setup](https://arxiv.org/html/2612.16196v1#S5.SS1)

## Open question

At a fixed prefix length, how does changing the suffix length affect the exposed load time? That comparison can help decide whether faster reads or a longer overlap window would save more time.

## My notes
