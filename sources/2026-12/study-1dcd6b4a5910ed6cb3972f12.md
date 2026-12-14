---
id: "1dcd6b4a5910ed6cb3972f12"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3669940.3707256"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "arXiv:2405.04437v3 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2405.04437v3"
sha256: "89017c3e7f5900cdf2b7295d647fc19bf45e674dddd3525ba86a5f203861c701"
pages: "18"
design_page: "8"
result_page: "10"
---

# vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention

[ASPLOS 2025](https://doi.org/10.1145/3669940.3707256) · [arXiv:2405.04437v3 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2405.04437v3)

## Bottleneck

Unknown output lengths make maximum-length KV cache reservations waste GPU memory and restrict batching. PagedAttention allocates memory incrementally but scatters blocks across virtual addresses, requiring host-side block tables and additional address lookups inside attention kernels.

## Mechanism

vAttention reserves contiguous virtual buffers for each layer’s keys and values and preallocates physical pages separately. Each request identifier selects a fixed buffer region. Before every forward pass, the runtime ensures that mapped pages cover each active request’s current context. Decode adds one token per iteration, so a background thread can prepare the next mapping during the preceding iteration. When a request exits mid-batch, FlashAttention’s batch index maps remaining queries to their original cache regions. A new request can reuse the vacated region’s physical mappings. [PDF page 8](https://arxiv.org/pdf/2405.04437v3#page=8)

## Reported evidence

On two NVLink-connected A100 80 GB GPUs running Yi-34B, Table 6 reports that vAttention reduced 192K-token prefill time from 170.7 seconds with paged FlashAttention-2 to 136.9 seconds. Attention computation alone fell from 131.8 to 98.8 seconds. Figure 9 reports 1.13× higher offline serving throughput against the same baseline on arXiv-Summarization. [PDF page 10](https://arxiv.org/pdf/2405.04437v3#page=10)

## Limits

Decode throughput roughly matched paged FlashAttention-2. Using 64 KB pages requires driver modifications. The prefill comparison does not specify page size.

## What to test

Under a fixed GPU memory budget, how does the throughput advantage change as requests shift from long prompts toward long outputs?
