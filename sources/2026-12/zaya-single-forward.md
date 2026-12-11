---
id: "5c78dedf260d6ba3a8947f49"
updated: "2026-12-10T00:00:00Z"
published: "2026-12-10T00:00:00Z"
source: "vllm-blog"
url: "https://vllm.ai/blog/2026-12-10-zaya1.5-8b-diffusion"
coverage: "Decoding mechanism and Performance section of the team blog post"
---

# ZAYA1.5-8B-Diffusion on vLLM: Drafting and Verifying in One Forward Pass

## How can a single forward pass draft and verify tokens?

ZAYA1.5-8B-Diffusion verifies the previous group of candidate tokens while drafting the next group. The rows serving these two tasks use different attention masks and share reads from the KV cache. The checkpoint was trained specifically for this drafting capability.

## How does the throughput gain change with concurrency?

The authors compared two decoding methods on the same model and one GB300, using selected agent and reasoning prompts, temperature 1 and a limit of 4096 output tokens per request. Relative to token-by-token autoregressive decoding, single-forward self-speculative decoding achieved 2.2× the output throughput with one request and 1.7× with 128 concurrent requests. Each pass processes 24 rows per request, so this computational cost grows with concurrency. [Performance, Figure 4](https://vllm.ai/blog/2026-12-10-zaya1.5-8b-diffusion#performance)

## Would another workload see a similar gain?

Record accepted tokens per forward pass, time per decoding step and concurrency before comparing throughput across workloads.
