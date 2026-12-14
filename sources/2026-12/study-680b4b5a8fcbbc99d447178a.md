---
id: "680b4b5a8fcbbc99d447178a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408495"
coverage: "paper"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "arXiv:2512.12949v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2512.12949v1"
sha256: "ce63d34d2f3077720829bb1025c8a4a77e84645ffd717909118776e0ebc21c09"
pages: "14"
design_page: "4"
result_page: "9"
---

# FlashFuser: Expanding the Scale of Kernel Fusion for Compute-Intensive Operators via Inter-Core Connection

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408495) · [arXiv:2512.12949v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2512.12949v1)

## Bottleneck

Transformer feed-forward layers can produce intermediate tensors exceeding the 227 KB of shared memory on one H100 multiprocessor. Executing consecutive matrix multiplications separately forces a global memory write and reread. Sharing memory across more multiprocessors increases capacity but reduces communication bandwidth.

## Mechanism

FlashFuser explores loop orders, tile sizes and thread block placement. It fills registers and local shared memory first, then places excess intermediate data in distributed shared memory within a cluster. When blocks split the first multiplication’s reduction dimension, they must combine their partial sums before applying the activation. Blocks then exchange intermediate slices during the second multiplication and reduce partial outputs before storage. The compiler rejects schedules that violate dependencies or capacity limits, ranks candidates by their slowest estimated memory transfer and profiles shortlisted kernels offline. [PDF page 4](https://arxiv.org/pdf/2512.12949v1#page=4)

## Reported evidence

On an NVIDIA H100 SXM, Figure 10a reports average kernel speedups of 2.4× over TensorRT and 3.1× over compiled PyTorch 2.6 across ten matrix multiplication chains with 128 rows. Figure 17 separately reports a 1.32× average end-to-end inference speedup over SGLang for the model suite in Tables VI and VII. [PDF page 9](https://arxiv.org/pdf/2512.12949v1#page=9)

## Limits

Runtime kernel selection assumes only the row count varies. Larger compute-bound models offer less opportunity to benefit from reduced memory traffic. Figure 17 omits batch size and sequence length.

## What to test

Does runtime kernel selection still reduce 99th-percentile inference latency against SGLang when continuous batching frequently changes the row count?
