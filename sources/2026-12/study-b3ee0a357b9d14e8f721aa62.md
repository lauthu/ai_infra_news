---
id: "b3ee0a357b9d14e8f721aa62"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/a86d17b6cd70366d56ab48d2a05a4df1-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/a86d17b6cd70366d56ab48d2a05a4df1-Paper-Conference.pdf"
sha256: "e2c2b23b681f228b7f4a80779e39d7ca6743756daac299a15e5b88fd492af84c"
pages: "26"
design_page: "6"
result_page: "4"
---

# Thresholds for sensitive optimality and Blackwell optimality in stochastic games

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/a86d17b6cd70366d56ab48d2a05a4df1-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/a86d17b6cd70366d56ab48d2a05a4df1-Paper-Conference.pdf)

## Bottleneck

Solving a discounted two-player zero-sum game can recover strategies that remain optimal as the discount factor approaches one. Choosing too small a discount risks selecting a strategy that later loses optimality, while iteration costs grow roughly inversely with the remaining distance to one.

## Mechanism

For finite perfect-information games with integer rewards and rational transitions, the authors express differences between stationary strategy values as rational functions. Clearing denominators produces integer polynomials. Bounding the distance between their roots and one identifies an interval where strategy rankings remain unchanged. When mean payoffs tie, d-sensitive optimality compares successive Laurent coefficients through order d. Deterministic transitions permit tighter coefficient bounds because each play follows a finite path into a repeating circuit. For roots of insufficient degree to apply the Mahler measure bound, the analysis falls back on Lagrange's bound. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/a86d17b6cd70366d56ab48d2a05a4df1-Paper-Conference.pdf#page=6)

## Reported evidence

For deterministic games with n states and an absolute integer reward bound independent of n, Theorems 1.3 and 1.5 improve the upper bound on −log(1−αBw) from Lagrange's O(n) to O(√n log n), where αBw is the Blackwell threshold. Theorem 3.3 also yields a pseudopolynomial algorithm for fixed d. [PDF page 4](https://papers.nips.cc/paper_files/paper/2025/file/a86d17b6cd70366d56ab48d2a05a4df1-Paper-Conference.pdf#page=4)

## Limits

The stochastic d-sensitive bound requires every stationary strategy pair to induce a single recurrent class. The improved Blackwell bounds still permit superpolynomial iteration costs.

## What to test

On small games with exactly computed strategy rankings, how closely does the certified threshold bound track the final change in optimal strategies?
