---
id: "kv-cache-decoding"
---

# Which KV-cache and decoding choices matter for the workload?

## Evidence by date

- **2026-12-11.** FlashInfer v0.7.7 expands batch-invariant kernel support on Blackwell and Rubin, including FP8 and NVFP4 KV caches. The release also adds a sparse-attention indexer for Rubin. [Source note](../sources/2026-12/2026-12-11-c1935918742482e8f3c91d06-b4ba7f23.md) · [Original source](https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.7)

- **2026-12-08.** For a long-context workload on four B200s, the HiSparse implementation reduced time to first token and increased time per output token. Both metrics matter when choosing admission limits. [Source note](../sources/2026-12/2026-12-08-63cc90e121952431e31d8c91-7a11b4d8.md) · [Original source](https://github.com/vllm-project/vllm/releases/tag/v0.35.0)

- **2026-12-22.** Spec-MK overlaps EAGLE3 drafting with target verification by fitting small pieces of draft work into gaps between GPU instructions. On one B200 at batch size one, the authors report 1.12× to 1.24× end-to-end speedups over their serial MegaKernel, the fastest of three baselines across five short-context Qwen3-1.7B tests. Preparing several possible continuations ahead of verification helped on private ad titles. All four public tests ran faster with that extra drafting disabled and the scheduling changes in place. [Source note](../sources/2026-12/2026-12-22-5257cacb776733988873e84c-ba3f9aff.md) · [Original source](https://arxiv.org/abs/2612.30452v1)

- **2026-12-29.** PaperWeekly links a disputed cache claim to LastKV, which lets all layers share the final layer’s keys and values for older chunks. After a 128K-token prefill on an 80 GB A100, a randomly initialized 3B model used 3.75 GiB of KV cache versus 36 GiB for a standard Transformer. In a separate 8B test on one H100, both systems delivered 67 end-to-end tokens/s for one 128K prompt. With 16 concurrent 128K sessions, LastKV delivered 141 aggregate output tokens/s versus 11.3 for the Transformer, which had to evict sessions. [Source note](../sources/2026-12/2026-12-29-07db3514b249cf9e72638292-078f8e77.md) · [Original source](https://mp.weixin.qq.com/s?__biz=MzIwMTc4ODE0Mw==&mid=2247724953&idx=1&sn=a554e6dff3c7a078f68298371003fdf7)

- **2026-12-31.** On an Apple M1 Max running Llama 3.1-8B in MLX, StreamingLLM kept 260 tokens in the 4K setting. Adding 3-bit TurboQuant cut their stored KV data from 34.1 to 18.2 MB. Table 6 reports 29.56× compression against the full FP16 context. A separate 67.1 MB FP16 copy let the cache rebuild after eviction. Median peak memory above the pre-inference level rose from 804 to 851 MB. In the 512-token setting the combined cache had the lowest peak of the three methods tested. [Source note](../sources/2026-12/2026-12-31-416f23db3646a9bae14eef0d-4a28ddae.md) · [Original source](https://arxiv.org/abs/2612.46622v1)

- **2026-12-31.** Batching lets requests share a weight read. During dense decoding, each still has to read its own key and value history. Tencent’s survey shows how attention design and GPU placement change that cost. For one 1,048,576-token request, its model puts Hy4’s KV cache at 90.5 GiB versus 320 GiB for Hy3. With eight-way tensor parallelism the comparison reverses per GPU, at 90.5 versus 40 GiB. These are capacity estimates across different models, with Hy3 extrapolated to that length. [Source note](../sources/2026-12/2026-12-31-0d274853224e15a86f94f4a2-cf316cd6.md) · [Original source](https://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA==&mid=2649812523&idx=1&sn=d9db8438223892f1f239ae94d2c8f50e)

<!-- end of generated evidence -->

## Reader notes
