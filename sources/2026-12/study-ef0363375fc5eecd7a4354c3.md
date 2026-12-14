---
id: "ef0363375fc5eecd7a4354c3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol20/p835-huang.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2027"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "PVLDB volume 20 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol20/p835-huang.pdf"
sha256: "d78466570635af15e32e0cd5c87c5398ae80a8f0e4d6a03639a0cadb8be4c7e9"
pages: "14"
design_page: "6"
result_page: "10"
---

# Taming Multi-Dimensional Skew in Sparse Matrix Multiplication with Contention-Aware Scheduling

[VLDB 2027](https://www.vldb.org/pvldb/vol20/p835-huang.pdf) · [PVLDB volume 20 PDF](https://www.vldb.org/pvldb/vol20/p835-huang.pdf)

## Bottleneck

In parallel sparse matrix multiplication, partitions with equal operation counts can produce very different output volumes. Scheduling dense rows together also makes private accumulators compete for shared cache space. Dispatching individual rows improves balance but sacrifices spatial locality.

## Mechanism

Adaptive morsel scheduling uses output counts from the symbolic phase to group consecutive rows into blocks with roughly equal numbers of output nonzeros, targeting half the L2 cache capacity. With output volume approximately fixed, operations per output nonzero indicate how much computation each block requires. The scheduler sorts blocks by this ratio. Most threads process the low end while two smaller groups approach the high-cost region from opposite directions. Threads that finish early help the remaining groups. The scheduler disables simultaneous multithreading when any block exceeds a contention threshold. The hybrid variant uses sorting for low ratios and hashing for high ratios. [PDF page 6](https://www.vldb.org/pvldb/vol20/p835-huang.pdf#page=6)

## Reported evidence

Figure 12(a) reports 1.53 GFLOPS for AMS-HASH versus 0.97 GFLOPS for statically scheduled HASH when squaring a scale-17 Graph500 matrix with edgefactor 16 on a 32-core Intel Xeon Gold 6430 with CXL memory expansion. [PDF page 10](https://www.vldb.org/pvldb/vol20/p835-huang.pdf#page=10)

## Limits

Sorting overhead can reverse the advantage on extremely sparse matrices. Sensitivity to the chosen thread group sizes is unreported.

## What to test

With hashing and thread count fixed, does mixing blocks by compression factor reduce both cache misses and runtime on skewed production joins?
