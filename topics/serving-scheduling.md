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

- **2026-12-15.** When a burst fills the KV cache, Downshift drops low bits from running requests to free whole blocks. The same CUDA graph keeps decoding. In the authors’ vLLM 0.26 replay of FreeInference sessions with Qwen3-8B on one RTX PRO 6000 Max-Q, 99.0% of requests met both targets (first token within 2 s and mean time per output token at most 100 ms), versus 73.0% for FP8 KV offload with the same 64 GiB host budget. Downshift reached 86.8% without its host prefix cache. Default demotion can change tokens. [Source note](../sources/2026-12/2026-12-15-1329e4d00f567b01956d72c8-544f156e.md) · [Original source](https://arxiv.org/abs/2612.18060v1)

- **2026-12-15.** A hybrid model can have every prefix KV block in memory and still need to rerun prefill if the matching recurrent state is missing. Premix uses RadixGraph to track which prefixes can resume and what each would cost to restore. Across three hybrid models and three agent traces on NVIDIA B200s, the authors report 2.8× the prompt throughput of vLLM, the strongest baseline on average, at a 10-second P99 time-to-first-token target. The replay measures the prefill node only. [Source note](../sources/2026-12/2026-12-15-240e56574b1d70f47284de47-544f156e.md) · [Original source](https://arxiv.org/abs/2612.17776v1)

- **2026-12-15.** Spreading DeepSeek-V4.1-Flash experts across 64 Ascend 950DT NPUs shortened the mean decode step from 17.32 ms at DEP32 to 15.80 ms at DEP64. With 32 requests per NPU, vLLM Ascend reports 6,604.65 output tokens/s/NPU, up 10.29% as total concurrency doubled. The 128K test used balanced routing and synthetic draft acceptance. In the separate batch sweep, throughput peaked at 11,062.70 tokens/s/NPU at batch 256, where the equivalent per-user rate fell to 43.21 tokens/s. [Source note](../sources/2026-12/2026-12-15-6bfd82d25488aa0480596d60-81daeeb6.md) · [Original source](https://vllm.ai/blog/2026-12-14-atlas-950-superpod-deepseek-v41-flash)

- **2026-12-15.** Each Qwen3.5 397B GRPO step needs 512 finished trajectories. NVIDIA sizes TensorRT LLM rollout to keep the trainer busy, splitting prefill and decode at 56 and 64 Vera Rubin GPUs and combining them at 1,024. In MLPerf Training v6.1, the fastest 64-GPU TensorRT LLM submission reached target accuracy in 24.82 minutes versus 32.18 for the other engine shown. At 1,024 GPUs the gap narrowed to 10.44 versus 10.94 minutes. These scores cover training and exclude validation. [Source note](../sources/2026-12/2026-12-15-1bbfacbf7e00fdfc8d140d18-1913aaae.md) · [Original source](https://developer.nvidia.com/blog/nvidia-tensorrt-llm-delivers-fastest-mlperf-v6-1-rl-training-on-nvidia-vera-rubin/)

- **2026-12-15.** Qingcheng AI reports a peak of 1,321 tokens/s for single-request text generation with DeepSeek-V4.1-Flash on eight Ascend 950DT NPUs. Its kernel splits FP8 activations into six FP4 components to reuse expert weights. On AgentX, the reported per-user averages were 843.01 output tokens/s and 277.20 tokens/s end to end. The reproduction instructions fix acceptance at 0.502 and concurrency at one. This release leaves prefill unoptimized. [Source note](../sources/2026-12/2026-12-15-1ab607b1306874a9e6779791-92756677.md) · [Original source](https://mp.weixin.qq.com/s?__biz=MzA3MzI4MjgzMw==&mid=2651080768&idx=1&sn=14f7d9ba9ce2e2abde68f0630247962a)

<!-- end of generated evidence -->

## Reader notes
