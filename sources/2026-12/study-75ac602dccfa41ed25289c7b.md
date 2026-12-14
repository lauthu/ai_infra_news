---
id: "75ac602dccfa41ed25289c7b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/18ab6eac1334e336a54fc81cad539bf5-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/18ab6eac1334e336a54fc81cad539bf5-Paper-Conference.pdf"
sha256: "5b3cb0612a3ed8da5a2e99ef8bd234190ba7d95e495f69fdcf33d64d270bd2ab"
pages: "40"
design_page: "5"
result_page: "10"
---

# SpecMER: Fast Protein Generation with K-mer Guided Speculative Decoding

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/18ab6eac1334e336a54fc81cad539bf5-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/18ab6eac1334e336a54fc81cad539bf5-Paper-Conference.pdf)

## Bottleneck

This domain-specific decoding study asks how to interpret measured throughput when the candidates being evaluated also differ in quality.

## Mechanism

The study treats throughput and the properties of the returned sequences as separate outcomes. The systems question is whether a change in the selection objective invalidates a direct comparison with ordinary sampling. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/18ab6eac1334e336a54fc81cad539bf5-Paper-Conference.pdf#page=5)

## Reported evidence

Table 5 compares the fastest reported configurations on one NVIDIA RTX A6000. Ordinary speculative decoding has a higher average token rate than the proposed method on this benchmark. The comparison with a single model alone gives a different ordering. [PDF page 10](https://papers.nips.cc/paper_files/paper/2025/file/18ab6eac1334e336a54fc81cad539bf5-Paper-Conference.pdf#page=10)

## Limits

The reported averages concern a specialized workload. They cannot establish latency improvements for interactive text generation or equivalence of the outputs.

## What to test

Would the same ordering hold in a general text serving benchmark with a fixed output distribution and identical batching policy?
