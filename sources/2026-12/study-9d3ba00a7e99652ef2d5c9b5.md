---
id: "9d3ba00a7e99652ef2d5c9b5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/de-castro25a.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/de-castro25a/de-castro25a.pdf"
sha256: "fd60fc2b5542a1f2e1b9e4f5c99de353c7ae61daad13e17de4de42792d65a477"
pages: "12"
design_page: "12"
result_page: "9"
---

# EncryptedLLM: Privacy-Preserving Large Language Model Inference via GPU-Accelerated Fully Homomorphic Encryption

[ICML 2025](https://proceedings.mlr.press/v267/de-castro25a.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/de-castro25a/de-castro25a.pdf)

## Bottleneck

Encrypted GPT-2 inference must evaluate nonlinear functions without exposing client inputs or intermediate activations. More accurate polynomial approximations can require deeper arithmetic circuits and additional ciphertext refreshes. These refreshes account for at least half of every layer's runtime in the reported implementation.

## Mechanism

The client encrypts token embeddings, and the server evaluates them using the CKKS approximate arithmetic scheme. Polynomial approximations replace nonlinear operations, and precomputed estimates of each layer's softmax maximum avoid expensive encrypted comparisons. The OpenFHE GPU extension connects transform and basis conversion kernels into a complete bootstrapping routine that restores capacity for further encrypted computation. Keeping evaluation keys and intermediate data on the GPU avoids repeated transfers. Independent inputs can share unused ciphertext slots, although fully occupied operations such as GeLU receive no batching benefit. [PDF page 12](https://raw.githubusercontent.com/mlresearch/v267/main/assets/de-castro25a/de-castro25a.pdf#page=12)

## Reported evidence

Figure 2 reports approximately 200× faster execution on an NVIDIA A100 80 GB PCIe than stock OpenFHE on a 2.4 GHz Intel Xeon for one unbatched encrypted GPT-2 small forward pass. Both use identical activation approximations and bootstrapping algorithms. Timing covers token position 128 with preceding tokens already processed. [PDF page 9](https://raw.githubusercontent.com/mlresearch/v267/main/assets/de-castro25a/de-castro25a.pdf#page=9)

## Limits

The accuracy benchmarks evaluate the approximations in plaintext. They leave encrypted generation quality over repeated passes unverified. The protocol also provides no guarantee that the server returns a correct result.

## What to test

At 128-bit security, can encrypted GPT-2 meet a document summarization deadline including prompt processing while maintaining the plaintext model's output quality?
