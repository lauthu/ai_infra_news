---
id: "0ea2ed74964799dd065873a2"
updated: "2026-12-11T05:00:00Z"
published: "2026-12-11T05:00:00Z"
source: "arxiv"
url: "https://arxiv.org/abs/2612.16196v1"
coverage: "Sections 2.3, 3.4 and 5.1 of the paper"
---

# BraidKV: Bandwidth-Demand-Aware KV Cache Placement for Agentic LLM Serving

## Why can the GPU stall on a KV-cache hit?

Multi-turn agent requests often reuse long prefixes. A KV block found in DRAM or on SSD may still reach the GPU too late for the next layer. BraidKV uses each request's available load time to decide how many blocks to place in each storage tier. It overlaps writeback, loading and computation.

## How long does the GPU wait for KV data?

The authors ran Qwen3-30B with vLLM on an H20 server and replayed two agent traces, SWE and TraceLab. Before optimization, KV loading that could not overlap with computation accounted for 23%–29% of total prefill time. To assess the scheduling policy's benefit, compare the time-to-first-token (TTFT) results in Section 5. [Section 2.3, Motivation](https://arxiv.org/html/2612.16196v1#S2.SS3) · [Section 5, Evaluation](https://arxiv.org/html/2612.16196v1#S5)

## What changes with shorter suffixes?

A shorter suffix leaves less computation time to load the same amount of KV data. Compare your workload's prefix and suffix length distributions with those in the paper to estimate how much loading can overlap with computation. [Table 1 and experimental setup](https://arxiv.org/html/2612.16196v1#S5.SS1)
