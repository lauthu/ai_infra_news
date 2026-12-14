---
id: "29fc7ce6dfb574135fdd19ec"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/57d8ebf4c2f050a6485f370d47656a9e-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Distributed Training"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/57d8ebf4c2f050a6485f370d47656a9e-Paper-Conference.pdf"
sha256: "717f90e1d7879f8e6790f5f44ccfe7ab32b0d6bc46ee0407cc4a878d16f6a4e9"
pages: "32"
design_page: "4"
result_page: "22"
---

# ParaRNN: Unlocking Parallel Training of Nonlinear RNNs for Large Language Models

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/57d8ebf4c2f050a6485f370d47656a9e-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/57d8ebf4c2f050a6485f370d47656a9e-Paper-Conference.pdf)

## Bottleneck

Training nonlinear recurrent language models usually serializes computation across tokens because each hidden state requires its predecessor. Linear recurrences admit parallel scans, but restricting the cell to linear state transitions limits its expressiveness.

## Mechanism

ParaRNN treats all hidden states as unknowns in one system. Each Newton iteration computes residuals and Jacobians at every position. Since each equation involves only adjacent states, the corrections form an affine recurrence whose updates compose associatively. A parallel prefix scan supplies all corrections. Diagonal recurrent weights reduce the Jacobians to scalars per channel for ParaGRU and two-by-two blocks for ParaLSTM. CUDA threads solve short chunks locally and combine boundary equations across warps. For very long sequences, additional kernels resolve dependencies between blocks. The linear backward pass needs one reverse scan with transposed Jacobians. [PDF page 4](https://proceedings.iclr.cc/paper_files/paper/2026/file/57d8ebf4c2f050a6485f370d47656a9e-Paper-Conference.pdf#page=4)

## Reported evidence

Tables 4 and 5 report average training step times for 2.9B-class models on SlimPajama using four nodes with eight H100 GPUs each. With 512 sequences of 2,048 tokens per step, ParaGRU took 326 ms, ParaLSTM 400 ms, Mamba2 393 ms and the DCLM Transformer 267 ms. [PDF page 22](https://proceedings.iclr.cc/paper_files/paper/2026/file/57d8ebf4c2f050a6485f370d47656a9e-Paper-Conference.pdf#page=22)

## Limits

Three Newton iterations sufficed for the tested cells. Slower convergence could erase the parallel advantage. Diagonal recurrent weights also prevent interaction between hidden channels within a cell.

## What to test

At the intended context length, does ParaRNN still shorten training steps when required to match sequential hidden states and gradients?
