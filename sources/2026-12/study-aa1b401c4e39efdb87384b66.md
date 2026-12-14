---
id: "aa1b401c4e39efdb87384b66"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/fff96431843f625a90c5a9a4d969ec9e-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/fff96431843f625a90c5a9a4d969ec9e-Paper-Conference.pdf"
sha256: "55cce8eca544a143272fba2ab83d57adfbf7c3a97e4b091332cfdd5d8eed2af5"
pages: "20"
design_page: "5"
result_page: "9"
---

# Subspace Networks: Scaling Decentralized Training with Communication-Efficient Model Parallelism

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/fff96431843f625a90c5a9a4d969ec9e-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/fff96431843f625a90c5a9a4d969ec9e-Paper-Conference.pdf)

## Bottleneck

Pipeline-parallel transformer training transfers activations forward and their gradients backward across device boundaries. Slow internet links stall successive stages, while lossy compression can accumulate errors through the network and impair convergence.

## Mechanism

Subspace Networks constrains attention and feedforward output projections to a shared low-dimensional row space. Residual additions preserve this constraint after removing the fixed embedding contributions. Each stage stores the fixed token embedding table and reconstructs positional embeddings locally, allowing the sender to transmit only the remaining activation coordinates. The receiver expands those coordinates and restores the fixed terms. Backpropagation uses the same basis because gradient components orthogonal to it vanish when multiplied by the constrained projection weights. Periodic gradual basis updates accommodate changing gradient directions. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/fff96431843f625a90c5a9a4d969ec9e-Paper-Conference.pdf#page=5)

## Reported evidence

Table 1 reports 12-hour training experiments on OpenWebText, BookCorpus and WikiText using an eight-layer, 2B-parameter model on A10g GPUs. With simulated 80 Mbps links, compressed GPipe achieved 592.41 tokens per second against 36.12 for uncompressed decentralized GPipe. The centralized 100 Gbps baseline achieved 602.57 tokens per second. Section 6.3 separately reports nearly 100× inference speedup at 80 Mbps. [PDF page 9](https://papers.nips.cc/paper_files/paper/2025/file/fff96431843f625a90c5a9a4d969ec9e-Paper-Conference.pdf#page=9)

## Limits

Preserving gradient products with constrained weights does not establish Equation 10’s stronger claim of recovering every activation gradient. Any component outside the shared subspace is discarded.

## What to test

Do parameter gradients match an uncompressed copy of the constrained network across a basis update, including gradients through residual connections?
