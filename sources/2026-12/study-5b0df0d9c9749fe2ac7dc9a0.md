---
id: "5b0df0d9c9749fe2ac7dc9a0"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/b0a844fbfd7f5840baeec02a8e7e406d-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/b0a844fbfd7f5840baeec02a8e7e406d-Paper-Conference.pdf"
sha256: "630d8f00c8f3124d12a5ea04da5129edfbdbdac3cadbc18602bca46b76f07123"
pages: "29"
design_page: "6"
result_page: "7"
---

# TPP-SD: Accelerating Transformer Point Process Sampling with Speculative Decoding

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/b0a844fbfd7f5840baeec02a8e7e406d-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/b0a844fbfd7f5840baeec02a8e7e406d-Paper-Conference.pdf)

## Bottleneck

Transformer temporal point processes generate events in continuous time. Thinning can require several target evaluations per accepted timestamp, while direct autoregressive sampling still runs the encoder once per event. Parallel verification must respect each event’s dependence on earlier events.

## Mechanism

A small transformer proposes successive waiting times from lognormal mixtures and event types from categorical distributions. The target scores the entire block in parallel. Verification proceeds in order, checking each interval before its type using target-to-draft density and probability ratios capped at one. The first rejection invalidates subsequent proposals. The sampler replaces the rejected component using the normalized positive difference between target and draft distributions. For continuous intervals, rejection sampling with target proposals avoids computing the normalization integral. Accepted and replacement probability mass together recover the target distribution. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/b0a844fbfd7f5840baeec02a8e7e406d-Paper-Conference.pdf#page=6)

## Reported evidence

Table 1 reports a mean 5.743× speedup over target-only autoregressive sampling across three seeds for synthetic univariate Hawkes sequences with AttNHP and ten-event drafts. The Kolmogorov–Smirnov statistic for rescaled intervals was 0.027 versus 0.029. The paper specifies an RTX 4090 for training but leaves sampling hardware and wall-time units unspecified. [PDF page 7](https://papers.nips.cc/paper_files/paper/2025/file/b0a844fbfd7f5840baeec02a8e7e406d-Paper-Conference.pdf#page=7)

## Limits

Algorithm 1 redraws both components after an early rejection, although Appendix A.2 proves each correction separately. Excessively long drafts can also make sampling slower than autoregression.

## What to test

With identical waiting-time distributions but different event-type probabilities, does the implementation preserve the joint event distribution after type rejections?
