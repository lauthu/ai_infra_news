---
id: "4f3ab9cf51edbd43be6c30c3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3750487"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "Public repository copy"
evidence_url: "https://nns-research-group.github.io/paper/sigcomm25_lxy.pdf"
sha256: "db168ec2d62775eb7021a153e19decfaeaebd6a9ee31bf86b8a49e95233c84e0"
pages: "15"
design_page: "8"
result_page: "12"
---

# Software-based Live Migration for RDMA

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3750487) · [Public repository copy](https://nns-research-group.github.io/paper/sigcomm25_lxy.pdf)

## Bottleneck

Commodity RDMA adapters keep connection state inaccessible to migration software and continue executing requests after a container freezes. Rebuilding thousands of connections during the pause prolongs downtime, while switching connections prematurely risks losing completions or leaving peers with stale memory keys.

## Mechanism

During memory pre-copy, MigrRDMA maps registered regions at their original virtual addresses and replays resource creation calls in dependency order. The modified RDMA library translates queue identifiers and access keys so applications retain their original values. At cutover, both endpoints buffer new requests while outstanding sends drain. For two-sided operations, the receiver waits until its completed receive count matches the peer’s posted send count. MigrRDMA reposts unmatched receives after migration and delivers saved completions before polling the new hardware queue. [PDF page 8](https://nns-research-group.github.io/paper/sigcomm25_lxy.pdf#page=8)

## Reported evidence

On servers with Mellanox ConnectX-5 100 Gbps adapters, Figure 6 reports that migrating a worker running unmodified RDMA Hadoop added 3 seconds to job completion time for TestDFSIO and EstimatePI, versus 20 seconds for Hadoop’s native failover. TestDFSIO throughput fell 12.5% with migration and up to 65.8% with failover. The evaluation omits the TestDFSIO data volume. [PDF page 12](https://nns-research-group.github.io/paper/sigcomm25_lxy.pdf#page=12)

## Limits

Every communication partner must run the modified RDMA stack and have enough spare queue pairs to establish replacement connections in advance.

## What to test

If network delays trigger the drain timeout, does each outstanding atomic increment take effect exactly once after replay?
