---
id: "a8c037f97a6e44d5ad7f4d50"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/308224aa2da89a3b4257d95b8b2be634-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/308224aa2da89a3b4257d95b8b2be634-Paper-Conference.pdf"
sha256: "3beb7d55bc0f0745f46176435e0bd54d155e57c99d7147f69ab862212db70734"
pages: "43"
design_page: "4"
result_page: "41"
---

# Sketched Adaptive Distributed Deep Learning: A Sharp Convergence Analysis

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/308224aa2da89a3b4257d95b8b2be634-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/308224aa2da89a3b4257d95b8b2be634-Paper-Conference.pdf)

## Bottleneck

Distributed adaptive training must reduce the bytes exchanged per round without substantially increasing the rounds needed for convergence. Compression perturbs both moments in the adaptive update ratio, while minibatch noise and momentum complicate high-probability guarantees for models with millions of parameters.

## Mechanism

After several local gradient steps, clients sketch their parameter changes using a shared random linear projection that changes each round. Linearity lets the server average and broadcast compressed updates directly. In the analyzed AMSGrad variant, clients and server reconstruct separate sketch portions for momentum and squared updates. A coordinatewise running maximum stabilizes the second moment, and a small denominator offset prevents division by zero. The proof bounds curvature error along Hessian eigenvectors and treats accumulated centered noise as a martingale. [PDF page 4](https://papers.nips.cc/paper_files/paper/2025/file/308224aa2da89a3b4257d95b8b2be634-Paper-Conference.pdf#page=4)

## Reported evidence

Theorem 3.4 gives a high-probability O(1/√T) bound on the average squared gradient norm under smoothness, sub-Gaussian noise and prescribed learning rates. In Table 8, five clients training ResNet101 on CIFAR-10 on an NVIDIA A100 cluster at 160,000 bytes per epoch achieved 17.8% final validation error with SADL versus 27.7% with CDAdam, averaged over three runs. [PDF page 41](https://papers.nips.cc/paper_files/paper/2025/file/308224aa2da89a3b4257d95b8b2be634-Paper-Conference.pdf#page=41)

## Limits

Without rapid Hessian spectral decay, the bound can deteriorate to O(d/√T) for d parameters. Network bandwidth and elapsed training times are unreported.

## What to test

Does SADL reduce elapsed time to a fixed validation error after including projection costs on bandwidth-limited clients?
