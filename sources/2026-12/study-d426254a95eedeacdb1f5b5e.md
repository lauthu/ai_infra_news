---
id: "d426254a95eedeacdb1f5b5e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi26/presentation/gao"
coverage: "paper"
venue: "NSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "NSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi26-gao.pdf"
sha256: "3468c555be4607e771f1e956f3dd9c7c73f829b8d008e107b594f3fe9d5a07c2"
pages: "17"
design_page: "7"
result_page: "10"
---

# FENIX: Enabling In-Network DNN Inference with FPGA-Enhanced Programmable Switches

[NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/gao) · [NSDI 2026 proceedings PDF](https://www.usenix.org/system/files/nsdi26-gao.pdf)

## Bottleneck

Programmable switches can forward traffic at multi-terabit rates but lack the arithmetic and memory needed for complex neural classifiers. An attached FPGA supports richer models but cannot accommodate the full traffic stream.

## Mechanism

FENIX maintains a circular history of packet lengths and arrival intervals for each flow, replacing the oldest observations when full. The switch looks up a sampling probability using elapsed time and packet count since the previous feature export. Transmission requires both successful sampling and sufficient tokens, with replenishment constrained by link and accelerator capacity. The FPGA executes the quantized neural network using 8-bit arithmetic and pairs predictions with separately queued flow identifiers in arrival order. A lightweight switch classifier supplies provisional results while accelerator predictions are pending. [PDF page 7](https://www.usenix.org/system/files/nsdi26-gao.pdf#page=7)

## Reported evidence

Section 7.2 and Table 2 report packet-level macro-F1 of 0.907 for the FENIX convolutional model versus 0.814 for BoS on USTC-TFC using the Tofino 2 and Xilinx ZU19EG prototype. The comparison does not specify offered traffic load. Terabit-scale experiments used simulation. [PDF page 10](https://www.usenix.org/system/files/nsdi26-gao.pdf#page=10)

## Limits

Averaging the harmonic means of the twelve published precision and recall pairs for that FENIX column gives approximately 0.823. This discrepancy leaves the reported classification advantage uncertain.

## What to test

Can hardware replay at increasing traffic rates reproduce the reported macro-F1 from independently accumulated per-class confusion counts?
