---
id: "ebfe6f4b9f00ca0f83e35efa"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/c1397359f98b2f6b4e6b980dc7e935f8-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Other Systems | GPU Kernel"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/c1397359f98b2f6b4e6b980dc7e935f8-Paper-Conference.pdf"
sha256: "4e022ac12ca02db011785be5ac035c6bf6b2b381ff8bd94a7d9d566e3e637d25"
pages: "32"
design_page: "5"
result_page: "8"
---

# Accelerating Parallel Diffusion Model Serving with Residual Compression

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/c1397359f98b2f6b4e6b980dc7e935f8-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/c1397359f98b2f6b4e6b980dc7e935f8-Paper-Conference.pdf)

## Bottleneck

Sequence-parallel diffusion inference repeatedly exchanges keys and values across GPUs because every image or video patch needs global attention. Consecutive denoising steps transmit nearly identical activations. Reusing older activations hides some transfer latency but leaves communication volume unchanged and can degrade generation quality.

## Mechanism

CompactFusion initializes a shared reference with one uncompressed denoising step. The sender then compresses the difference between the current activation and the previous reconstruction. These differences typically have smaller magnitudes than full activations and incur less quantization error. Both endpoints add the decoded update to their reference. Computing the next difference against that reconstruction incorporates information lost during compression, limiting cumulative drift. The framework wraps all-gather and point-to-point transfers and overlaps compression kernels with communication in Ring Attention. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/c1397359f98b2f6b4e6b980dc7e935f8-Paper-Conference.pdf#page=5)

## Reported evidence

Table 1 reports 7.57 seconds per image for Compact-2bit versus 8.05 for DistriFusion and 10.89 for Ring Attention on four PCIe-connected L20 GPUs running 28-step FLUX.1-dev with COCO prompts. Fréchet Inception Distance against the original model’s outputs improved from 9.91 for DistriFusion to 3.26. [PDF page 8](https://papers.nips.cc/paper_files/paper/2025/file/c1397359f98b2f6b4e6b980dc7e935f8-Paper-Conference.pdf#page=8)

## Limits

Fast interconnects leave less time to hide compression. On four H20 GPUs with NVLink, Compact-Lowrank took 11.99 seconds versus 7.54 seconds for Ring Attention. Timing error bars are unavailable.

## What to test

At what interconnect bandwidth does two-bit compression cease to reduce end-to-end latency against Ring Attention while meeting a fixed image fidelity threshold?
