# Investigating SGLang HiCache load-back with AI Infra News

**Question.** When the host cache hits but time to first token (TTFT) stays high, what should we test first?

**Recommendation.** First measure how long the GPU actually waits for the next layer's KV data. If that wait is visible on the CUDA MHA JIT path, compare the default load quota with a quota of 8. Keep eviction, prefix matching and backup behavior unchanged. The retrieval and code checks below ran on December 14, 2026. The GPU experiment is a proposal.

## Reproduce the search

The [installed skill](../README.md#install-the-ai-infra-news-skill) read a public snapshot with 829 source IDs, including 766 conference notes. Both project installations returned the same shortlists. The first sync downloaded the data, a second conditional request found no changes, and the queries ran offline. The public index evolves, so ranking may change.

```sh
NEWS=.agents/skills/ai-infra-news/scripts/news.py
python3 -B "$NEWS" sync
python3 -B "$NEWS" --offline search "SGLang KV cache offloading" --reviewed-only
python3 -B "$NEWS" --offline study "HiCache" --coverage paper
python3 -B "$NEWS" --offline search "layer cache hit" --limit 2
python3 -B "$NEWS" --offline get 134d9f87b16c04106b784b00
python3 -B "$NEWS" --offline get a3b76db8b6d9815a14490baf
```

The first query returned ECHO, HotPrefix and DirectKV. It missed Strata because full-text search requires all terms to match. Searching for the component name alone returned Strata and KVFlow. The third query surfaced BraidKV as a lead on per-layer stalls. Always read the underlying paper before using an unreviewed digest as evidence.

| Retrieved evidence | Relevance to this question |
| --- | --- |
| [Strata](https://lauthu.github.io/ai_infra_news/study/134d9f87b16c04106b784b00/) pairs transfer-heavy requests with enough prefill work to hide host reads. [Section 5.2.1](https://www.usenix.org/system/files/osdi26-xie-zhiqiang.pdf#page=10) and [Figure 8](https://www.usenix.org/system/files/osdi26-xie-zhiqiang.pdf#page=11) report up to 3.2× the SGLang-HiCache output throughput at matched mean TTFT on LooGLE with Llama-3.1-8B-Instruct and one H200. | Closest mechanism. A short uncached suffix leaves little compute to overlap a long prefix load. The result combines scheduling and data movement. It gives no isolated estimate for changing the copy grid or for p95 TTFT. |
| [ECHO](https://lauthu.github.io/ai_infra_news/study/a3b76db8b6d9815a14490baf/) reports up to 2.15× SGLang generation throughput with 4-bit DeepSeek-V3.2-Exp on eight H20s. [Figure 12(a)](https://www.usenix.org/system/files/osdi26-liu-guangda.pdf#page=12) uses 318 simultaneous InfiniteBench requests with 80K–100K inputs and 256 output tokens. | Sparse attention selects positions during decoding. This comparison cannot establish a TTFT gain for a dense prefix restored before prefill. |
| [BraidKV](https://arxiv.org/html/2612.16196v1#S2.SS3) connects placement to the time available to fetch each layer's blocks. | Useful diagnostic for separating cache hits from latency saved. The implementation targets vLLM, so check the SGLang path independently. |

## Check the implementation

Pinned [SGLang revision](https://github.com/sgl-project/sglang/commit/68aa558e6e57f93a3cc73d1332d3cee48f73d28f). This trace assumes ordinary host-to-device restoration through the CUDA MHA pool, kernel I/O and `layer_first` layout.

1. The [scheduler](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/srt/managers/scheduler.py#L5735-L5741) starts the queued loads before preparing the extend batch. The [controller](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/srt/managers/cache_controller.py#L1329-L1356) merges them, moves indices and may wait for prior writes to recycled pages.
2. [Transfers run layer by layer](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/srt/mem_cache/l2_transfer.py#L235-L279). The [MHA consumer](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/srt/mem_cache/kv/layout/mha.py#L425-L436) waits on a [GPU event](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/srt/managers/cache_controller.py#L95-L100) for the corresponding layer. This path already supports overlap.
3. [The load duration histogram](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/srt/observability/metrics_collector.py#L2738-L2745) spans the merged copy loop, including gaps between submissions. It excludes queue and fence waits. A short copy span can coexist with a long TTFT.

## One controlled experiment

- **Trace first.** Timestamp request enqueue, index preparation, copy start and layer-ready events. On the compute stream, mark the point immediately before its first wait for each layer. On a common GPU timeline, estimate exposed wait as `max(0, layer_ready − consumer_arrival)`. Avoid counting the same event twice for K and V. Check for competing work, queueing and fences before attributing latency to the copy grid.
- **Change one setting.** Leave `SGLANG_HICACHE_LOAD_BLOCK_QUOTA` unset for A. Set it to `8` for B and restart with the same model, GPU, dtype, topology, page size and scheduling configuration. [The host pool](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/srt/mem_cache/pool_host/mha.py#L529-L590) applies it to JIT loads and keeps the backup quota intact. Check logs and kernel traces for fallback and for a switch between [register and TMA kernels](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/kernels/ops/kvcache/hicache.py#L268-L285). The [register kernel](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L458-L465) caps grid size by available work. Confirm that the grid actually changes.
- **Replay matched requests.** Warm up JIT compilation and use identical prompts with a host-resident prefix absent from GPU memory. Verify equal hit tokens and transferred bytes. Sweep short and long uncached suffixes, first in isolation and then with concurrent decoding. Compare deterministic output tokens and check first-step logits against the baseline within the chosen dtype tolerance.
- **Decide on unprofiled runs.** Compare p50/p95 TTFT at matched offered load, time per output token and output throughput across repeated runs. Keep the change only if it reduces exposed wait and improves the target TTFT without a material decode regression. If the delay is before the copy, inspect admission and queueing. If layer data is already ready, extra blocks may simply compete with decoding.

## When to test scheduling instead

The [Strata baseline](https://www.usenix.org/system/files/osdi26-xie-zhiqiang.pdf#page=9) used SGLang v0.4.5 with the authors' implementation of HiCache, page size 32 and `cudaMemcpyAsync`. The transfer path here uses a JIT kernel. A more informative comparison for mixed traffic is [Figure 11 and Section 5.3.3](https://www.usenix.org/system/files/osdi26-xie-zhiqiang.pdf#page=12). On Qwen2.5-14B, H200 and LooGLE, the authors report an incremental 11% and 12% increase in peak throughput from balanced batching for shuffled and maximum cache-distance traffic, respectively. Neither quantity measures tail latency.

If the short-suffix bucket stalls while compute-heavy requests are already queued, hold the copy quota fixed for a separate experiment. At [prefill admission](https://github.com/sgl-project/sglang/blob/68aa558e6e57f93a3cc73d1332d3cee48f73d28f/python/sglang/srt/managers/scheduler_components/prefill_admission.py#L1475-L1522), keep the queue head and estimate copy time from unique host bytes and measured bandwidth. Within a bounded same-priority window, prefer a request whose remaining prefill can cover that time. Preserve existing admission limits. Never wait for new arrivals to fill the window. Check per-bucket and overall tail latency, queue time, throughput and output equivalence against the existing order. A single-request trace is a useful negative control.
