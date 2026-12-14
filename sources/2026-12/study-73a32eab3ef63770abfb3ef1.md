---
id: "73a32eab3ef63770abfb3ef1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/yao"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-yao.pdf"
sha256: "6e166a78f77ca4ce220644cc252c66d96d29fe1e05ff19b239be041e40eeeb7a"
pages: "19"
design_page: "6"
result_page: "10"
---

# OpenTela: Unifying Decentralized Computing Resources for Heterogeneous LLM Serving (Operational Systems)

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/yao) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-yao.pdf)

## Bottleneck

Interactive inference needs stable endpoints and healthy replicas, but Slurm allocations expire or move between nodes. Pooling heterogeneous GPUs across institutions could absorb demand spikes, yet participating clusters lack a shared control plane and impose different provider trust constraints.

## Mechanism

OpenTela workers advertise hardware and models through gossip. Each peer merges registry updates by retaining the highest lifecycle state for each session, preventing stale announcements from reviving evicted sessions. Recovered workers rejoin with fresh identifiers. The ingress reads its local registry, filters candidates by trusted provider and balances requests across eligible replicas. A separate centralized placement scheduler estimates operator costs, simulates concurrent batching and selects GPU allocations and parallelism configurations subject to memory and hardware constraints. [PDF page 6](https://www.usenix.org/system/files/osdi26-yao.pdf#page=6)

## Reported evidence

For a synthetic three-model workload with 24 A100s and 32 GH200s, Table 1 shows OpenTela assigning CodeLlama-34B 16 GH200s and 10 A100s versus 16 A100s under the memory-proportional memP policy. The text reports higher aggregate throughput without quantifying the gain. Separately, Figure 5 attributes about 10% of median time to first token to orchestration for Qwen3-1.7B on one GH200 at 1, 4 and 16 requests per second. [PDF page 10](https://www.usenix.org/system/files/osdi26-yao.pdf#page=10)

## Limits

Running allocations remain fixed as demand changes. Clients must retry interrupted streams because another replica cannot transparently resume partial generation.

## What to test

Under production trace replay with Slurm preemptions, does OpenTela improve 95th-percentile completion time over memP after counting client retries?
