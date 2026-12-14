---
id: "f7e9419fda5dfc9c46888c73"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=RuZ80yl71h"
coverage: "paper"
venue: "MLSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "MLSys 2025 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2025/file/2d04d97593c8c33d415337f408ed0e1b-Paper-Conference.pdf"
sha256: "bb7269b0ea78df0dc2e54f754cf08e0fbcb9dbfd84e301c6bae90e2267d38d20"
pages: "18"
design_page: "6"
result_page: "10"
---

# SampleAttention: Near-Lossless Acceleration of Long Context LLM Inference with Adaptive Structured Sparse Attention

[MLSys 2025](https://openreview.net/forum?id=RuZ80yl71h) · [MLSys 2025 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2025/file/2d04d97593c8c33d415337f408ed0e1b-Paper-Conference.pdf)

## Bottleneck

Dense attention makes long-prompt prefill increasingly expensive because computation grows quadratically with sequence length. Fixed sparsity budgets waste work on highly selective heads and risk discarding important context on heads with more diffuse attention.

## Mechanism

SampleAttention targets the minimum attention probability mass retained across query rows. It estimates which blocks preserve that mass by computing causal attention for the last 128 queries of each equally sized chunk. Sampling multiple locations captures columns that fade toward the prompt’s end. For each head and chunk, it ranks blocks along columns and diagonal offsets independently, selects enough blocks to meet separately tuned thresholds, then extends and merges the selected stripes into a mask for a modified FlashAttention2 kernel. Decoding retains dense attention and an uncompressed cache. [PDF page 6](https://proceedings.mlsys.org/paper_files/paper/2025/file/2d04d97593c8c33d415337f408ed0e1b-Paper-Conference.pdf#page=6)

## Reported evidence

Figure 11(b) reports a 5.29× speedup in time to first token over FlashAttention2 for ChatGLM4-9B with synthetic million-token RULER inputs at batch size one on a single 80 GB A100. At 128K with both thresholds set to 0.90, increasing sampling from one to two chunks raised the RULER score from 82.89 to 84.70 while speedup fell from 1.92× to 1.89× in Table 3. [PDF page 10](https://proceedings.mlsys.org/paper_files/paper/2025/file/2d04d97593c8c33d415337f408ed0e1b-Paper-Conference.pdf#page=10)

## Limits

The million-token benchmark reused 128K tuning and provides no corresponding task accuracy score. Sampling can miss important patterns between sampled blocks.

## What to test

Does the 128K configuration preserve at least 99% of dense retrieval accuracy at one million tokens when evidence falls between sampled query blocks?
