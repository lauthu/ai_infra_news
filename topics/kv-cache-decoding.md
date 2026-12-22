---
id: "kv-cache-decoding"
---

# Which KV-cache and decoding choices matter for the workload?

## Evidence by date

- **2026-12-11.** FlashInfer v0.7.7 expands batch-invariant kernel support on Blackwell and Rubin, including FP8 and NVFP4 KV caches. The release also adds a sparse-attention indexer for Rubin. [Source note](../sources/2026-12/2026-12-11-c1935918742482e8f3c91d06-b4ba7f23.md) · [Original source](https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.7)

- **2026-12-08.** For a long-context workload on four B200s, the HiSparse implementation reduced time to first token and increased time per output token. Both metrics matter when choosing admission limits. [Source note](../sources/2026-12/2026-12-08-63cc90e121952431e31d8c91-7a11b4d8.md) · [Original source](https://github.com/vllm-project/vllm/releases/tag/v0.35.0)

- **2026-12-22.** Spec-MK overlaps EAGLE3 drafting with target verification by fitting small pieces of draft work into gaps between GPU instructions. On one B200 at batch size one, the authors report 1.12× to 1.24× end-to-end speedups over their serial MegaKernel, the fastest of three baselines across five short-context Qwen3-1.7B tests. Preparing several possible continuations ahead of verification helped on private ad titles. All four public tests ran faster with that extra drafting disabled and the scheduling changes in place. [Source note](../sources/2026-12/2026-12-22-5257cacb776733988873e84c-ba3f9aff.md) · [Original source](https://arxiv.org/abs/2612.30452v1)

<!-- end of generated evidence -->

## Reader notes
