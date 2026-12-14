---
id: "28a0d7efae49ae93b3cfa152"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/fd1eff9dd295df50a41f2521942fa31d-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/fd1eff9dd295df50a41f2521942fa31d-Paper-Conference.pdf"
sha256: "f5e8dd6238cc7326149cbfe6be66952fb0e8c3094104519698d732c877a3ddca"
pages: "27"
design_page: "6"
result_page: "9"
---

# MeCeFO: Enhancing LLM Training Robustness via Fault-Tolerant Optimization

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/fd1eff9dd295df50a41f2521942fa31d-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/fd1eff9dd295df50a41f2521942fa31d-Paper-Conference.pdf)

## Bottleneck

During pipeline-parallel pretraining, assigning a failed stage to its neighbor can double that worker’s memory and computation. Reserving spare capacity restricts batch size, while an overloaded worker stalls the pipeline. Approximating gradients risks degrading model quality.

## Mechanism

MeCeFO retrieves the failed stage’s weights and optimizer state from the corresponding stage in another data-parallel replica. The neighbor executes both stages’ full forward passes but retains only feedforward inputs. During backpropagation it bypasses attention through residual connections, so only unaffected replicas contribute to the affected layers’ attention gradient averages. It reconstructs feedforward activations and approximates weight gradients using periodically refreshed leading right singular vectors of each weight matrix. The recovered worker retrieves the updated state from its neighbor. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/fd1eff9dd295df50a41f2521942fa31d-Paper-Conference.pdf#page=6)

## Reported evidence

For LLaMA-7B pretraining on C4 with 32 A100 GPUs, Table 2 reports 106,470 tokens/s for MeCeFO, 48,140 for Oobleck and 9,820 for Bamboo under simulated high-frequency failures. Throughput fell 4.18%, 28.09% and 20.84%, respectively, against each system’s fault-free run. MeCeFO’s validation perplexity rose from 14.92 to 15.16 in Table 3. [PDF page 9](https://papers.nips.cc/paper_files/paper/2025/file/fd1eff9dd295df50a41f2521942fa31d-Paper-Conference.pdf#page=9)

## Limits

Failures were sampled per iteration. The convergence proof assumes bounded relative gradient errors and analyzes momentum SGD, whereas training used AdamW. The paper leaves recovery unspecified when every replica skips the same attention layer.

## What to test

Under correlated failures across replicas, does MeCeFO reach a common validation perplexity faster than Oobleck when recovery time is included?
