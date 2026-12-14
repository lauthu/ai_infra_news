---
id: "3ce35ca13cff21e2910d4e09"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/33201f38001dd381aba2c462051449ba-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/33201f38001dd381aba2c462051449ba-Paper-Conference.pdf"
sha256: "af4d71e9cbd2ff9f781f6e4a08da3acb928b5f350bf01dd48901cd7a206c63cc"
pages: "35"
design_page: "5"
result_page: "7"
---

# Infinite-Width Limit of a Single Attention Layer: Analysis via Tensor Programs

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/33201f38001dd381aba2c462051449ba-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/33201f38001dd381aba2c462051449ba-Paper-Conference.pdf)

## Bottleneck

Gaussian approximations obscure how random attention scores affect a single wide layer at initialization. Scaling dot products by 1/n drives scores toward zero, while taking infinitely many heads averages away variability that persists with finitely many heads.

## Mechanism

The analysis extends Tensor Programs to track query–key dot products scaled by 1/√n as scalar variables shared across output coordinates. With independent Gaussian projection matrices and bounded pseudo-Lipschitz input activations, the limiting scores form a joint Gaussian vector independent of the limiting projected values. Within a head, score covariance depends on both query and key input correlations. Scores from different heads have zero covariance. Conditioning on the scores fixes the softmax weights, making each output a linear combination of Gaussian values with a score-dependent variance. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/33201f38001dd381aba2c462051449ba-Paper-Conference.pdf#page=5)

## Reported evidence

Theorem 3.1 and Example 3.1 predict a generally non-Gaussian mixture at infinite width whose variance matches the infinite-head Gaussian prediction. Figure 1 reports decreasing mean log KL divergence to the predicted limit across ten simulation trials per width from 16 to 1,024 with two heads and four tokens. Hardware is unspecified. [PDF page 7](https://papers.nips.cc/paper_files/paper/2025/file/33201f38001dd381aba2c462051449ba-Paper-Conference.pdf#page=7)

## Limits

The analysis fixes sequence length and batch size. Lemma D.11 also leaves a proof gap because its covering radii can depend on width, undermining the claimed uniform convergence.

## What to test

For longer sequences at fixed head count, does the predicted mixture reproduce empirical output tail probabilities more accurately than a variance-matched Gaussian?
