---
id: "50833a9a4c7f85ddd0cc3abd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3803597"
coverage: "paper"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Other Systems | LLM Serving"
version: "Public repository copy"
evidence_url: "https://ipads.sjtu.edu.cn/_media/publications/picker-eurosys26.pdf"
sha256: "acbe04b1776e8637d996124725ea7f757bcba041445754293979e6857f81ba33"
pages: "20"
design_page: "8"
result_page: "12"
---

# Accurate and Ultra-Fast Launch-Time Validation of Idempotency for GPU Kernels

[EuroSys 2026](https://doi.org/10.1145/3767295.3803597) · [Public repository copy](https://ipads.sjtu.edu.cn/_media/publications/picker-eurosys26.pdf)

## Bottleneck

GPU checkpointing and scheduling systems must decide before execution whether an interrupted kernel can safely restart. The same kernel can overwrite its inputs when buffers overlap. A single static classification risks corrupting results or forcing unnecessary state saves.

## Mechanism

PICKER symbolically executes GPU binaries offline and compiles address expressions and path conditions into validation functions. At launch, it substitutes actual pointers and execution dimensions. When addresses increase monotonically with block and thread indices, evaluating the endpoints bounds each instruction’s accesses without enumerating every thread. PICKER checks the assumptions behind that proof at launch and rejects instances that violate them. It approves replay only when all possible read and write ranges are disjoint, ensuring that execution cannot overwrite its own inputs. [PDF page 8](https://ipads.sjtu.edu.cn/_media/publications/picker-eurosys26.pdf#page=8)

## Reported evidence

On an Intel i7-13700 and NVIDIA GV100, 42% of TVM instances took over 1 ms to validate with Base, which enumerates threads. PICKER’s maximum was under 1 µs (Figure 6b). Across five TVM inference models, simplified Asymmetric Resilience incurred 155% to 4,496% overhead when checkpointing every launch. With PICKER, end-to-end overhead peaked at 3.39% (Figure 8a). [PDF page 12](https://ipads.sjtu.edu.cn/_media/publications/picker-eurosys26.pdf#page=12)

## Limits

All 609 TVM launches were idempotent. Across all six workloads, PICKER recorded zero false positives but missed 18.54% of idempotent instances, mostly because addresses depended on device memory.

## What to test

On unseen PyTorch batches mixing in-place and out-of-place updates, how many checkpoints can PICKER skip while reproducing uninterrupted outputs after forced restarts?
