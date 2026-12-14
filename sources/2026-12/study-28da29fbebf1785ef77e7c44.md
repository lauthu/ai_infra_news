---
id: "28da29fbebf1785ef77e7c44"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap819.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "arXiv:2508.01989v1 preprint, title matched to SC 2026"
evidence_url: "https://arxiv.org/pdf/2508.01989v1"
sha256: "18bff2a8369fc1d5f5a253dbaebca33a7b810f6dd1d20f1f35dc93cef6bac8b5"
pages: "17"
design_page: "10"
result_page: "14"
---

# Prefill-Decode Aggregation or Disaggregation? Unifying Both for Goodput-Optimized LLM Serving

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap819.html) · [arXiv:2508.01989v1 preprint, title matched to SC 2026](https://arxiv.org/pdf/2508.01989v1)

## Bottleneck

Long summarization prompts compete with ongoing decoding for GPU time. Sharing instances improves first-token latency but slows subsequent tokens. Reserving separate decode instances reduces interference while leaving fewer GPUs to clear prefill queues. Both arrangements lose goodput when applications constrain both latencies.

## Mechanism

TaiChi mixes prefill and decode on two instance types with different prefill chunk sizes. The proxy estimates queueing, execution and applicable cache transfer times, then chooses the feasible instance with the fewest queued prompt tokens. Decoding starts on small-chunk instances to protect short responses whose lengths are unknown. Under memory pressure, TaiChi migrates requests with the longest outputs so far and their caches to large-chunk instances. Earlier fast tokens leave room for slower ones in the average. Requests return when average token latency exceeds 96% of its limit in the experiments. [PDF page 10](https://arxiv.org/pdf/2508.01989v1#page=10)

## Reported evidence

Figure 16a reports Qwen2.5-14B ArXiv summarization on a single-node testbed with eight 80 GB A100 GPUs connected by NVLink. At 90% compliance with a 4-second first-token limit and 70 ms per subsequent token on average, TaiChi sustained 27% more requests per second than vLLM aggregation with 512-token chunks and 77% more than vLLM disaggregation. Exact absolute rates are unavailable in the text. [PDF page 14](https://arxiv.org/pdf/2508.01989v1#page=14)

## Limits

The experiments used Poisson arrivals. Frequent return migrations can displace other requests, particularly when decode capacity is insufficient.

## What to test

At what interconnect bandwidth does cache migration erase TaiChi’s goodput advantage over tuned aggregation on the same summarization workload?
