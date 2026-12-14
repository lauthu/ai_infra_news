---
id: "3ae3f003136675ae2cb8def1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi26/presentation/li-shengwei"
coverage: "paper"
venue: "NSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "NSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi26-li-shengwei.pdf"
sha256: "537de93c8b94231a0223bc8580972ce913381b55c87936110759e40c7570352a"
pages: "20"
design_page: "8"
result_page: "11"
---

# Di-PS: System-Algorithm Co-Design for Asynchronous and Heterogeneous Cross-cluster LLM Training at Scale

[NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/li-shengwei) · [NSDI 2026 proceedings PDF](https://www.usenix.org/system/files/nsdi26-li-shengwei.pdf)

## Bottleneck

Cross-cluster language model training exchanges roughly 400 GB per synchronization for a 100-billion-parameter model. The slowest link constrains AllReduce, while synchronous updates leave faster clusters idle. Asynchronous updates recover utilization but can destabilize training as local models fall behind.

## Mechanism

After local AdamW steps, clusters push model layers directly to CPU servers that partition the outer optimizer. A leader allows a short grace period for additional arrivals. Each server subtracts incoming weights from current global weights. The leader combines the resulting pseudo-gradient norms per cluster and standardizes them using exponentially weighted statistics. By default, a score exceeding three times the recent maximum excludes that cluster across every server, keeping contributors consistent across layers. Servers weight accepted updates by tokens processed, clip the aggregate and apply Nesterov momentum before participants retrieve updated weights. [PDF page 8](https://www.usenix.org/system/files/nsdi26-li-shengwei.pdf#page=8)

## Reported evidence

In Figure 10, Di-PS delivered 1.11–1.13× the aggregate training throughput in tokens per second of asynchronous DiLoCo during heterogeneous weak scaling with LLaMA3.2-1B. The experiment expanded from eight clusters with four 3090 GPUs each to 16 real clusters with mixed GPU configurations. One cluster had 1 Gbps connectivity and the others 10 Gbps. [PDF page 11](https://www.usenix.org/system/files/nsdi26-li-shengwei.pdf#page=11)

## Limits

Early experiments with extreme performance disparities found that slow clusters could repeatedly produce rejected updates, wasting computation despite increasing aggregate throughput.

## What to test

Does adding the slowest cluster reduce wall-clock time to a fixed validation loss once rejected updates are accounted for?
