---
id: "serving-scheduling"
---

# How does scheduling affect inference latency and throughput?

## Evidence by date

- **2026-12-11.** CoRE shares a logical KV block across serving instances and frees redundant copies first. APP evicts trailing cache blocks that a context rewrite makes unusable. [Source note](../sources/2026-12/2026-12-11-12f50028d9622156ddfda7d0-fbcb081a.md) · [Original source](https://arxiv.org/abs/2612.16206v1)

- **2026-12-11.** KVCC lets a researcher express a KV-cache optimization in a PyTorch-like language. Its compiler maps those operations onto a plugin for the target serving engine. [Source note](../sources/2026-12/2026-12-11-ee442ef6274333add01f5cad-fbcb081a.md) · [Original source](https://arxiv.org/abs/2612.16243v1)

- **2026-12-11.** NVIDIA packages tested vLLM settings as profiles for particular model and GPU combinations. NIM can select a compatible optimized profile at startup. [Source note](../sources/2026-12/2026-12-11-64df14cbd47fdb479a0d99fc-225a24ef.md) · [Original source](https://vllm.ai/blog/2026-12-09-vllm-nvidia-nim-open-model-inference)

- **2026-12-05.** When decode admission backs up, SGLang refreshes device prefixes for queued requests to avoid reloading them. The release benchmark includes a deliberately saturated disaggregated setup. [Source note](../sources/2026-12/2026-12-05-fd9f9562ecf164b968996f35-e49a697b.md) · [Original source](https://github.com/sgl-project/sglang/releases/tag/v1.0.0)

- **2026-12-12.** RePrism is an LLM serving system that optimizes request scheduling and caching by exploiting dependencies and reuse opportunities across requests. [Source note](../sources/2026-12/2026-12-12-35fdf318639d07fdee0521b1-fbcb081a.md) · [Original source](https://arxiv.org/abs/2611.32545v2)

- **2026-12-12.** Kimi K3.1 Pro, a 2.78T-parameter model, runs up to 8.08× faster on NVIDIA Vera Rubin compared to NVIDIA GB300, with peak throughput reaching 175.8K tokens/s per GPU. [Source note](../sources/2026-12/2026-12-12-32a12b50a36d68919ceada3e-fbb238f0.md) · [Original source](https://vllm.ai/blog/2026-12-10-kimi-k31-pro-vera-rubin)

<!-- end of generated evidence -->

## Reader notes
