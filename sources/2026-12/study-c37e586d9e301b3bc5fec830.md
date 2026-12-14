---
id: "c37e586d9e301b3bc5fec830"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol19/p4480-chen.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | Other Systems"
version: "PVLDB volume 19 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol19/p4480-chen.pdf"
sha256: "24e14aa2df95f4d2480502881f7ca24f6e7151fb5fac1e0a7bfbe4363319a40d"
pages: "14"
design_page: "8"
result_page: "11"
---

# PolarKV: Tier Locally, Serve Globally - A KV Cache over Cloud Memory and Storage

[VLDB 2026](https://www.vldb.org/pvldb/vol19/p4480-chen.pdf) · [PVLDB volume 19 PDF](https://www.vldb.org/pvldb/vol19/p4480-chen.pdf)

## Bottleneck

Cloud prefix caching must combine high bandwidth for frequently reused states with affordable capacity for colder entries. Storage throughput depends on provisioned volume size, while moving entries between independently pooled tiers consumes network bandwidth tied to virtual machine specifications.

## Mechanism

PolarKV pairs each memory shard with block storage attached to the same virtual machine. A disk server shares the shard’s memory and asynchronously writes cold entries to storage. Reloads return to the paired memory shard, avoiding an additional transfer between virtual machines. Clients chain each token chunk’s hash to its predecessor so reuse depends on the entire preceding prefix. A metadata manager resolves addresses and locks entries during transfers. Clients access remote memory directly, and readers cannot consume partially written entries. If a node becomes unavailable, the inference engine recomputes missing states. [PDF page 8](https://www.vldb.org/pvldb/vol19/p4480-chen.pdf#page=8)

## Reported evidence

Figure 12 reports an equal traffic split for a production GLM-4.7 coding agent using SGLang. PolarKV with 40 H20 GPUs and 6 TB of storage achieved median end-to-end latency of 6.81 seconds versus 13.88 seconds for the node-local cache baseline with 216 H20 GPUs. The corresponding 90th percentiles were 24.91 and 49.73 seconds. [PDF page 11](https://www.vldb.org/pvldb/vol19/p4480-chen.pdf#page=11)

## Limits

Both clusters operated below saturation. The rollout cannot establish maximum throughput or isolate shard pairing from increased cross-node reuse.

## What to test

At equal capacity and bandwidth, does shard pairing reduce tail latency versus separate tiers as eviction traffic rises?
