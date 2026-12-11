---
id: "5007899b8645c5f530509321"
updated: "2026-12-11T05:00:00Z"
published: "2026-12-11T05:00:00Z"
source: "arxiv"
url: "https://arxiv.org/abs/2611.36722v2"
coverage: "Sections 4 and 6.1–6.2 of the paper"
---

# PipeLilt: Reducing Bubbles in Pipeline-Parallel LLM Serving

## What makes a pipeline stage wait?

When execution time varies across pipeline stages, both prefill chunk size and speculative draft length affect how long downstream stages wait. PipeLilt assigns model layers to stages offline, then chooses the prefill chunk size and draft length online.

## How much does the throughput gain depend on the baseline?

The authors replayed OpenSWE sessions on a single PCIe 5.0 server with eight RTX PRO 6000 Blackwell Server Edition GPUs. They ran Qwen3.8-27B in a two-stage pipeline and Qwen3.5-122B-A10B in a four-stage pipeline, both in BF16. With prefill and decode colocated, effective output-token throughput was 19.4% higher than vLLM for the two-stage model and 32.6% higher for the four-stage model. Against the paper's H&A baseline, which also assigns layers offline, the reported gains ranged from 4.0% to 14.2%. [Section 6, experimental setup and Figure 2](https://arxiv.org/html/2611.36722v2#S6)

## What would change on a different interconnect or with shorter requests?

Start with the breakdown of idle time in Section 3. Compare stage times under the same workload to establish how much time remains attributable to waiting between stages. [Section 3](https://arxiv.org/html/2611.36722v2#S3)
