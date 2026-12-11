---
id: "kv-cache-decoding"
---

# Which KV-cache and decoding choices matter for the workload?

## Evidence by date

- **2026-12-11.** FlashInfer v0.7.7 expands batch-invariant kernel support on Blackwell and Rubin, including FP8 and NVFP4 KV caches. The release also adds a sparse-attention indexer for Rubin. [Source note](../sources/2026-12/2026-12-11-c1935918742482e8f3c91d06-b4ba7f23.md) · [Original source](https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.7)

- **2026-12-08.** For a long-context workload on four B200s, the HiSparse implementation reduced time to first token and increased time per output token. Both metrics matter when choosing admission limits. [Source note](../sources/2026-12/2026-12-08-63cc90e121952431e31d8c91-7a11b4d8.md) · [Original source](https://github.com/vllm-project/vllm/releases/tag/v0.35.0)

<!-- end of generated evidence -->

## Reader notes
