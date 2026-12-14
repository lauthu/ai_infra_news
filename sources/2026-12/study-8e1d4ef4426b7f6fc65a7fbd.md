---
id: "8e1d4ef4426b7f6fc65a7fbd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi26/presentation/liu-yuhan"
coverage: "paper"
venue: "NSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi26-liu-yuhan.pdf"
sha256: "6e5b1df0135b567c9c08e17ad4c661b59ee3fa0014a1ff8cd61b4c8e0f6ffe63"
pages: "21"
design_page: "9"
result_page: "11"
---

# DroidSpeak: KV Cache Sharing Across Fine-tuned Model Variants

[NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/liu-yuhan) · [NSDI 2026 proceedings PDF](https://www.usenix.org/system/files/nsdi26-liu-yuhan.pdf)

## Bottleneck

Specialized models derived from the same foundation repeatedly prefill shared conversation histories. Reusing another model’s entire prefix cache saves computation but can sharply reduce receiver accuracy. Transferring cached states between GPU nodes also adds latency.

## Mechanism

DroidSpeak profiles contiguous layer ranges for each model pair using 50 HotpotQA contexts and records the best quality attainable for each number of recomputed layers. When sensitive layers are scattered, recomputing intervening layers avoids repeatedly importing mismatched sender embeddings. The sender first transfers embeddings for the entire prefix at the transition into the selected range. These embeddings suffice to restart computation, so the receiver rebuilds that range while fetching the other layers’ cached keys and values on a separate GPU stream. When requests queue, the system selects the smallest recomputation range meeting its accuracy target. [PDF page 9](https://www.usenix.org/system/files/nsdi26-liu-yuhan.pdf#page=9)

## Reported evidence

Section 5.2 reports 1.7–3.1× faster prefill than full vLLM prefill across eight model pairs, including transfer delays. The testbed comprised two nodes with eight A100 GPUs each and 200 Gbps InfiniBand. Under Poisson arrivals on HotpotQA, Section 5.3 reports 2–4× the request throughput before excessive queuing, using configurations within 1% accuracy loss. [PDF page 11](https://www.usenix.org/system/files/nsdi26-liu-yuhan.pdf#page=11)

## Limits

Sharing requires a common foundation model. Even related variants may lack a small sensitive layer subset, and domain drift can invalidate offline profiles.

## What to test

After a workload shifts domains, does the original layer profile preserve receiver accuracy within 1% while meeting the first-token latency target?
