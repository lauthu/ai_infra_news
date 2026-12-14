---
id: "9d2bf1aa212b6da7a2c4d981"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/ea17f1a1685d65e66af19da44471b9ae-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/ea17f1a1685d65e66af19da44471b9ae-Paper-Conference.pdf"
sha256: "7ff5971b41427ce524904367c071ccff9da25f83ac7bacdb74ba7b26c067d75d"
pages: "18"
design_page: "16"
result_page: "7"
---

# PARD: Accelerating LLM Inference with Low‑Cost PARallel Draft Model Adaptation

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/ea17f1a1685d65e66af19da44471b9ae-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/ea17f1a1685d65e66af19da44471b9ae-Paper-Conference.pdf)

## Bottleneck

Vanilla speculative decoding requires a separate draft pass for each proposed token, consuming memory bandwidth and reducing the benefit of parallel verification. Draft heads that reuse target features require separate training for each target variant.

## Mechanism

PARD adapts one small model per target family. The first proposal uses the known prefix. Later positions receive that prefix followed by copies of a shared mask token, removing dependencies on earlier predictions. The draft model produces all candidates together and the target verifies them in parallel. During adaptation, conditional dropping retains every next-token example and progressively fewer examples at longer prediction horizons, subject to a minimum retention rate. A later position becomes ineligible if an earlier mask providing required keys and values was dropped. The trainer compacts retained positions and rebuilds the attention mask. [PDF page 16](https://proceedings.iclr.cc/paper_files/paper/2026/file/ea17f1a1685d65e66af19da44471b9ae-Paper-Conference.pdf#page=16)

## Reported evidence

For LLaMA3.1-8B on HumanEval using vLLM and an A100 40 GB GPU, Table 1 reports 264.88 tokens per second for PARD, 233.43 for EAGLE-3, 155.47 for vanilla speculative decoding and 73.07 for autoregressive decoding. The table reports 3.63× acceleration over autoregressive decoding, below the abstract’s 3.67×. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/ea17f1a1685d65e66af19da44471b9ae-Paper-Conference.pdf#page=7)

## Limits

Table 5 shows PARD’s speedup falling to 1.33× at batch size 16, behind vanilla speculation at 1.41×. The inference draft length for this sweep is unspecified.

## What to test

At what concurrency does PARD cease to outperform vanilla speculative decoding on the deployment’s actual prompt mix?
