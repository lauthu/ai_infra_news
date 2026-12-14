---
id: "e834ca1db379948ce4c5dcca"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol19/p5175-liang.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "PVLDB volume 19 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol19/p5175-liang.pdf"
sha256: "59cb8b34fdf9282abe746fdfd182fd55a1658d411298549bced38ab3e300d48c"
pages: "14"
design_page: "7"
result_page: "12"
---

# Structure Sparsification and Sparsity Estimation for Efficient Sparse Matrix Multiplication

[VLDB 2026](https://www.vldb.org/pvldb/vol19/p5175-liang.pdf) · [PVLDB volume 19 PDF](https://www.vldb.org/pvldb/vol19/p5175-liang.pdf)

## Bottleneck

Sparse matrix chains in graph queries require estimates of intermediate nonzero counts to choose an efficient multiplication order. Cheap estimators accumulate errors along the chain, while exact counts still leave redundant computations on entries that cannot contribute to the final product.

## Mechanism

CoreMat sweeps backward and forward through the chain, intersecting occupied column indices with occupied row indices of adjacent matrices. Removing unmatched entries preserves every complete multiplication path. Under the no-cancellation assumption, each output row’s nonzero count equals its number of distinct reachable output columns. Ranger assigns each surviving output column independent uniform samples paired with their negatives. Propagating coordinatewise maxima backward recovers both extrema without double-counting columns reached through multiple paths. For mean sample range r, the estimated count is 2/(1 − r) − 1. A single reachable column produces zero range and an exact count of one. A calibrated cost model uses subchain estimates to choose multiplication order. [PDF page 7](https://www.vldb.org/pvldb/vol19/p5175-liang.pdf#page=7)

## Reported evidence

Figure 19 compares complete FreeBase matrix-chain multiplication on dual Intel Xeon Gold 6338 processors, using 16 threads by default. CoreMat with Ranger and MKL outperformed LayeredGraph with MKL and RS-estimator with MKL. For six matrices, the reported end-to-end speedup is 2.5×, but the text leaves the specific comparator and absolute times unspecified. [PDF page 12](https://www.vldb.org/pvldb/vol19/p5175-liang.pdf#page=12)

## Limits

Signed contributions can cancel at reachable positions, causing Ranger to overestimate numeric nonzero counts even as sampling increases.

## What to test

How much must CoreMat prune before its savings outweigh extraction and planning costs compared with Ranger and MKL on the original matrices?
