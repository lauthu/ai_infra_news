---
id: "0937ec2961f2efafc317e61e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00127"
coverage: "paper"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "Public repository copy"
evidence_url: "https://99dhl.github.io/assets/pdf/hpca25_facil.pdf"
sha256: "8aa2cca00887f8c6ffdeb6449be7049490b50035dcb14d0b50a2a604519af879"
pages: "14"
design_page: "7"
result_page: "9"
---

# FACIL: Flexible DRAM Address Mapping for SoC-PIM Cooperative On-device LLM Inference

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00127) · [Public repository copy](https://99dhl.github.io/assets/pdf/hpca25_facil.pdf)

## Bottleneck

Single-query inference on edge devices uses the same weights for GPU matrix multiplication during prefill and near-bank matrix-vector products during decoding. The GPU expects contiguous virtual addresses, while processing in memory requires alignment across banks. Duplicating weights strains memory capacity, and rearranging them for each prompt delays the first token.

## Mechanism

FACIL selects an address mapping from the matrix dimensions, precision, memory geometry and processing unit configuration. The operating system records the mapping identifier in spare bits of each huge-page entry. The memory controller uses that identifier to select which address bits determine banks, channels and rows. This preserves the GPU’s row-major virtual view while keeping each matrix row in one bank when possible. In Figure 10, a 128 KB row exceeds the 64 KB available per processing unit, so two channels split the row and the host processor combines their partial sums. [PDF page 7](https://99dhl.github.io/assets/pdf/hpca25_facil.pdf#page=7)

## Reported evidence

For FP16 Llama3-8B on Jetson AGX Orin, Figure 13 reports a 2.89× geometric mean speedup in time to first token across prefill lengths over the SoC-PIM hybrid baseline. The estimate applies a simulated 2.1% slowdown to measured GPU matrix multiplication times and models baseline rearrangement costs with DRAMSim. [PDF page 9](https://99dhl.github.io/assets/pdf/hpca25_facil.pdf#page=9)

## Limits

Longer prompts dilute the fixed rearrangement cost. The evaluation lacks measurements on an integrated device with the modified controller.

## What to test

Under competing memory traffic, how much does FACIL reduce 95th-percentile first-token latency for short prompts?
