---
id: "9e1ecf3cce7f43d64e38472c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=wUtXB43Chi"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Distributed Training | LLM Serving"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/44c624d8f4e802453ad12593b2aa8e38-Paper-Conference.pdf"
sha256: "ff48f0a48caf7e0141ba11f760c587672b83535ab4ec86ae20294b73f445ddff"
pages: "21"
design_page: "6"
result_page: "18"
---

# FlashMask: Efficient and Rich Mask Extension of FlashAttention

[ICLR 2025](https://openreview.net/forum?id=wUtXB43Chi) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/44c624d8f4e802453ad12593b2aa8e38-Paper-Conference.pdf)

## Bottleneck

Packing documents or multiple answers to a shared question requires precise control over token visibility. Dense custom masks restore quadratic storage and memory traffic even when FlashAttention avoids materializing the attention score matrix.

## Mechanism

FlashMask represents each key column with one masked query interval in each triangular half of the matrix. Four endpoint arrays require linear space. For each block of columns, preprocessing computes minimum and maximum endpoints. If a query tile falls between the latest start and earliest end across those columns, all its masked scores would receive zero softmax weight. The forward kernel skips that tile before loading keys and values. Fully visible tiles need no element-wise masking. For partially masked tiles, the kernel checks individual intervals and sets excluded scores to negative infinity before softmax. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2025/file/44c624d8f4e802453ad12593b2aa8e38-Paper-Conference.pdf#page=6)

## Reported evidence

Table 5 reports combined forward and backward kernel times of 61.05 ms for FlashMask versus 81.08 ms for FlexAttention on an NVIDIA A100-SXM 80 GB. The shared-question workload used BF16, 32K-token sequences, 128K total tokens, head dimension 128 and 97% block sparsity. Forward alone was slower at 18.28 versus 17.49 ms. [PDF page 18](https://proceedings.iclr.cc/paper_files/paper/2025/file/44c624d8f4e802453ad12593b2aa8e38-Paper-Conference.pdf#page=18)

## Limits

Multiple disconnected masked regions within one triangular half of a column can exceed the representation. Sparse masks also offer little opportunity for skipping when most tiles remain partially visible.

## What to test

How much distributed preference-training time does FlashMask save over FlexAttention when answer boundaries rarely align with tile edges?
