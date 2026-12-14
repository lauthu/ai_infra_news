---
id: "7e0294bf3c2f54f3e13bee8d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol19/p455-guo.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "PVLDB volume 19 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol19/p455-guo.pdf"
sha256: "16eceddcc3a9d8499c16784207e62f24ecc815d83492cf713ad5ac1ba72095a9"
pages: "13"
design_page: "5"
result_page: "11"
---

# Optimal Approximate Matrix Multiplication over Sliding Windows

[VLDB 2026](https://www.vldb.org/pvldb/vol19/p455-guo.pdf) · [PVLDB volume 19 PDF](https://www.vldb.org/pvldb/vol19/p455-guo.pdf)

## Bottleneck

Streaming canonical correlation analysis needs the cross-product of the latest N paired columns. Storing the entire window is expensive, but compressing columns together complicates expiration. Detecting dominant directions after every arrival also makes repeated matrix decompositions costly.

## Mechanism

SO-COD maintains primary and auxiliary sketches. FastUpdate incrementally extends orthonormal bases and decomposes the product of their smaller coordinate matrices. For unit inputs, each singular value reaching εN triggers a timestamped snapshot. Projecting out that direction removes its rank-one contribution, allowing queries to append unexpired snapshots without double counting. Every N arrivals, the auxiliary sketch replaces the primary, bounding residual history to two windows. For varying column norms, thresholds double across layers, and queries skip layers whose capped snapshot queues no longer cover the window. [PDF page 5](https://www.vldb.org/pvldb/vol19/p455-guo.pdf#page=5)

## Reported evidence

For combined input dimension d, Theorems 2 and 3 give space bounds of O(d/ε) for unit columns and O((d/ε) log R) for squared norms between 1 and R. Across five unnormalized datasets, Figure 7(a) reports up to 13× faster average updates with FastUpdate than with Algorithm 3. Hardware and the dataset attaining the maximum are unspecified. [PDF page 11](https://www.vldb.org/pvldb/vol19/p455-guo.pdf#page=11)

## Limits

Algorithm 4 normalizes the residual without specifying how to handle a column already in the maintained span.

## What to test

With repeated unit columns crossing window boundaries, does FastUpdate remain numerically stable and satisfy the 8εN spectral error bound?
