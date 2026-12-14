---
id: "4919e986d9fcebe3eb2f403c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/maranjyan25a.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/maranjyan25a/maranjyan25a.pdf"
sha256: "f53b45f446e17293b9f2713c29ec2f0e6c7ec77d7a3bef529e924a00fdc568f9"
pages: "31"
design_page: "19"
result_page: "8"
---

# ATA: Adaptive Task Allocation for Efficient Resource Management in Distributed Machine Learning

[ICML 2025](https://proceedings.mlr.press/v267/maranjyan25a.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/maranjyan25a/maranjyan25a.pdf)

## Bottleneck

Greedy distributed gradient collection keeps every worker busy until a minibatch finishes, wasting computation on unfinished tasks. Assigning exactly the required gradients avoids that waste but risks extending each iteration when worker speeds vary unpredictably.

## Mechanism

ATA estimates each worker’s mean task duration from observed timings, subtracts a confidence margin and clips the estimate at zero. It distributes work uniformly among workers scoring zero until all scores become positive. A recursive allocator then adds one task at a time to minimize the largest product of task count and worker score. The allocations sum to the minibatch budget. Workers execute their shares sequentially while operating in parallel with one another. Only assigned workers supply new timing observations. ATA-Empirical scales confidence margins using individual empirical means. [PDF page 19](https://raw.githubusercontent.com/mlresearch/v267/main/assets/maranjyan25a/maranjyan25a.pdf#page=19)

## Reported evidence

Table 1 reports simulated stochastic gradient descent on a noisy convex quadratic with 23 gradients per iteration and 459 workers, emulated on Intel Xeon Gold 6248 processors. To reach an objective gap below 10⁻⁵, Greedy Task Allocation consumed 12.45 times ATA’s aggregate worker time. ATA required 6.36 times the elapsed runtime. [PDF page 8](https://raw.githubusercontent.com/mlresearch/v267/main/assets/maranjyan25a/maranjyan25a.pdf#page=8)

## Limits

The theory assumes independent draws from fixed sub-exponential timing distributions per worker. Logarithmic regret for the mean-load proxy still permits a multiplicative gap in expected completion time.

## What to test

On a shared training cluster with changing contention, how much aggregate worker time can ATA save within a fixed training deadline?
