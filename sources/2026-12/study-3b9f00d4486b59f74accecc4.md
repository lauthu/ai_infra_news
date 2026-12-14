---
id: "3b9f00d4486b59f74accecc4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3750467"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "Three-page conference paper · Public repository copy"
evidence_url: "https://xcwanandy.github.io/papers/2025/hermod-sigcomm25short.pdf"
sha256: "1ed3e633b853e39b81d69a09955548467949a3de5fa870671c9f676c93d52234"
pages: "3"
design_page: "2"
result_page: "2"
---

# Coflow Scheduling for LLM Training

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3750467) · [Three-page conference paper · Public repository copy](https://xcwanandy.github.io/papers/2025/hermod-sigcomm25short.pdf)

## Bottleneck

Mixture-of-experts training creates contention between expert exchanges, pipeline transfers and data-parallel synchronization. Schedulers that prioritize only selected communication types can delay transfers needed by the next computation, reducing overlap and extending training iterations.

## Mechanism

Hermod derives communication priorities from the training dependency graph, which is fixed by topology, parallelization and worker placement. It applies the same ordering across the cluster. Earlier microbatches receive priority. Within a microbatch, expert exchanges and pipeline transfers take precedence over data-parallel synchronization. Lower layer numbers resolve remaining ties. This ordering addresses contention across iteration boundaries, when the next forward pass needs early layers while gradient synchronization from the preceding backward pass is still underway. The objective is to let less urgent communication overlap computation without blocking dependent stages. [PDF page 2](https://xcwanandy.github.io/papers/2025/hermod-sigcomm25short.pdf#page=2)

## Reported evidence

Section 3 and Figure 2 report up to 1.78× speedup over Megatron at 40 Gbps in simulations of Qwen1.5-MoE training using FlexFlow and htsim. The simulated cluster used eight GPUs per server, a full-bisection fat-tree and 1 µs propagation delay. The GPU model and total GPU count for this bandwidth comparison are unspecified. [PDF page 2](https://xcwanandy.github.io/papers/2025/hermod-sigcomm25short.pdf#page=2)

## Limits

The evaluation provides no physical cluster measurements. Prioritizing whole coflows also leaves imbalances among individual transfers within an expert exchange unresolved, so a slow transfer can still delay dependent computation.

## What to test

On a physical cluster with increasingly skewed expert routing, does Hermod reduce tail iteration time relative to Lina without increasing stalls for parameter synchronization?
