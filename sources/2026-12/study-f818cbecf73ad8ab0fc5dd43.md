---
id: "f818cbecf73ad8ab0fc5dd43"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790194"
coverage: "abstract"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7134944802"
sha256: "bc3b893b9e71320eaab3ae96ab4eec38a56c92ee4dfa103b7c033280a8924622"
pages: "1"
design_page: "1"
result_page: "1"
---

# oFFN: Outlier and Neuron-aware Structured FFN for Fast yet Accurate LLM Inference

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790194) · [OpenAlex abstract](https://api.openalex.org/works/W7134944802)

## Bottleneck

Predicting zero feed-forward activations can eliminate weight reads and arithmetic during autoregressive decoding. Activation outliers complicate prediction, and frequently active neurons have different execution requirements from rarely active ones.

## Mechanism

oFFN rearranges feed-forward weights along both rows and columns to account for outliers during sparsity prediction and separate frequently active neurons from rarely active ones. It selects computation paths for individual neurons as batch size changes. [Abstract](https://api.openalex.org/works/W7134944802)

## Reported evidence

For autoregressive decoding in models converted to use ReLU activations, oFFN reports up to 2.01× faster end-to-end inference than dense inference and up to 5.46× acceleration within feed-forward layers. The authors describe accuracy loss as negligible. [Abstract](https://api.openalex.org/works/W7134944802)

## Limits

The abstract omits the execution hardware, model names, batch sizes, specific computation paths and numerical accuracy results. Generalization beyond ReLU-based models remains unestablished.

## What to test

During abrupt batch-size changes, does oFFN retain its decoding speedup over dense execution at matched accuracy after including sparsity prediction costs?
