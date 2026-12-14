---
id: "5afdd13b3220a386aec3feac"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3731569.3764850"
coverage: "paper"
venue: "SOSP"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "arXiv:2506.15961v2 (same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2506.15961v2"
sha256: "61b4791fc5568aa16705615627fadadc0eeacd88347be79962b036a8d77b641d"
pages: "21"
design_page: "7"
result_page: "11"
---

# TrainVerify: Equivalence-Based Verification for Distributed LLM Training

[SOSP 2025](https://doi.org/10.1145/3731569.3764850) · [arXiv:2506.15961v2 (same title as the venue paper)](https://arxiv.org/pdf/2506.15961v2)

## Bottleneck

Incorrect shard assignments or collective operations can silently alter training gradients. Floating-point drift complicates numerical comparisons, while directly verifying an entire training iteration overwhelms symbolic solvers with tensor elements and deeply nested expressions.

## Mechanism

TrainVerify represents logical and distributed training iterations as graphs over symbolic real numbers, including backward passes, gradient updates and metrics. Tensor lineage specifies how concatenating slices or summing partial values reconstructs logical tensors. Shape constraints shrink operands while retaining at least two terms in a nontrivial dot product so addition remains observable. Workers verify corresponding stages concurrently. Each checks that preceding output relations imply its input relations and that computation preserves the required output relations. Assumed upstream results remain provisional until every worker succeeds. [PDF page 7](https://arxiv.org/pdf/2506.15961v2#page=7)

## Reported evidence

Figure 8 reports under 2 minutes to verify an eight-GPU Llama 3 8B plan with parallel stage solving versus over 10 minutes with sequential solving. The reported verification hosts had a 48-core Xeon Silver 4310, four NVIDIA A6000 GPUs and 1 TB of memory each. Table 3 reports 47 hours for the 405B plan. [PDF page 11](https://arxiv.org/pdf/2506.15961v2#page=11)

## Limits

Theorem C.12 needs stronger assumptions. Identity and transpose agree at a diagonal position for every square input yet can differ elsewhere. Agreement at one index alone cannot establish the claimed general equivalence. Runtime implementations also remain outside verification.

## What to test

Does reduced-shape verification reject an erroneous transpose of square activations whenever verification at the original shape rejects it?
