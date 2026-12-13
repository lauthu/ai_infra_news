---
id: "serving-scheduling"
---

# How does scheduling affect inference latency and throughput?

## Evidence by date

- **2026-12-11.** CoRE shares a logical KV block across serving instances and frees redundant copies first. APP evicts trailing cache blocks that a context rewrite makes unusable. [Source note](../sources/2026-12/2026-12-11-12f50028d9622156ddfda7d0-fbcb081a.md) · [Original source](https://arxiv.org/abs/2612.16206v1)

- **2026-12-11.** KVCC lets a researcher express a KV-cache optimization in a PyTorch-like language. Its compiler maps those operations onto a plugin for the target serving engine. [Source note](../sources/2026-12/2026-12-11-ee442ef6274333add01f5cad-fbcb081a.md) · [Original source](https://arxiv.org/abs/2612.16243v1)

- **2026-12-11.** NVIDIA packages tested vLLM settings as profiles for particular model and GPU combinations. NIM can select a compatible optimized profile at startup. [Source note](../sources/2026-12/2026-12-11-64df14cbd47fdb479a0d99fc-225a24ef.md) · [Original source](https://vllm.ai/blog/2026-12-09-vllm-nvidia-nim-open-model-inference)

- **2026-12-05.** When decode admission backs up, SGLang refreshes device prefixes for queued requests to avoid reloading them. The release benchmark includes a deliberately saturated disaggregated setup. [Source note](../sources/2026-12/2026-12-05-fd9f9562ecf164b968996f35-e49a697b.md) · [Original source](https://github.com/sgl-project/sglang/releases/tag/v1.0.0)

- **2026-12-12.** RePrism pairs each ready call with a prompt representation and retains idle adapters or KV by expected future recovery work per byte. At 1.8 arriving sessions/s on one 24 GB RTX 3090, P95 session completion fell from 159.5 s with S-LoRA to 38.9 s. [Source note](../sources/2026-12/2026-12-12-35fdf318639d07fdee0521b1-fbcb081a.md) · [Original source](https://arxiv.org/abs/2611.32545v2)

- **2026-12-12.** On Kimi K3.1 Pro, agent sessions compete for KV storage between turns. Mooncake pooled spare prefill and decode HBM with host DRAM, adding 2,752 GiB at 2,176 concurrent sessions. The authors measured a 95.5% prefix-cache hit rate over one hour on Vera Rubin NVL72. [Source note](../sources/2026-12/2026-12-12-32a12b50a36d68919ceada3e-fbb238f0.md) · [Measurement](https://vllm.ai/blog/2026-12-10-kimi-k31-pro-vera-rubin#hbm-kv-pool-idle-hbm-as-extra-kv-capacity)

- **2026-12-13.** ServiceDebt, a request-shape-aware routing framework, reduces held-out scenario MAE from 175.0 to 27.3 ms and increases Spearman correlation from 0.562 to 0.981 relative to scalar pressure on a controlled Qwen3-8B dataset. [Source note](../sources/2026-12/2026-12-13-c4bad50e982d89811c2fa23b-fbcb081a.md) · [Original source](https://arxiv.org/abs/2612.15521v1)

- **2026-12-13.** Refit, a cluster reconfiguration framework, improves serving cost-efficiency by 45% on average (up to 70%) over optimized model deployment on existing cross-vendor clusters of NVIDIA and AMD GPUs across two models and three workloads. [Source note](../sources/2026-12/2026-12-13-206515060f46f766ce09acdf-fbcb081a.md) · [Original source](https://arxiv.org/abs/2612.15982v1)

<!-- end of generated evidence -->

## Reader notes
