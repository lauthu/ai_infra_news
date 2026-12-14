---
id: "1d90d2221d801683efbbfed6"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap392.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "SC 2026 IEEE Computer Society proceedings PDF"
evidence_url: "https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuzIZdlNC/pdf"
sha256: "5a65ddf446178d7d894c2112d63d3254ad775b7cf2f1214c5e6a3b7837942c8f"
pages: "15"
design_page: "7"
result_page: "9"
---

# DistFP: Scaling Floating-Point In-Network AllReduce on In-Path Programmable Switches

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap392.html) · [SC 2026 IEEE Computer Society proceedings PDF](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuzIZdlNC/pdf)

## Bottleneck

Floating-point gradient AllReduce strains programmable switches with integer-only arithmetic. In FPISA, alignment and renormalization each consume nearly an entire pipeline stage, limiting a deployed Tofino 1 to two parallel aggregation instances. Moving these operations to GPUs competes with training.

## Mechanism

DistFP keeps operations that update shared reduction state on the switch. Each worker’s FPGA SmartNIC extracts exponents and signed mantissas. The switch returns the maximum exponent per element so workers can align their mantissas before the switch sums them. SmartNICs renormalize and assemble the results. Since the next batch’s exponent reduction is independent of the current mantissa sum, workers combine both requests in one packet. An exponent-only packet starts the pipeline and a mantissa-only packet drains it. The switch ignores duplicate contributions after retransmission. [PDF page 7](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuzIZdlNC/pdf#page=7)

## Reported evidence

On eight A100 nodes connected through a Tofino 1 at 100 Gb/s, Figure 16 shows FP32 AllReduce bandwidth plateauing at 256 KB for DistFP-32 versus at least 64 MB for NCCL Ring. Figure 18 reports average iteration speedups over NCCL of 1.09× on four nodes and 1.14× on eight for Qwen-1.8B LoRA fine-tuning on Guanaco with BF16 mixed precision. [PDF page 9](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuzIZdlNC/pdf#page=9)

## Limits

Four-node BF16 aggregation was slower than NCCL because small payloads limited bandwidth efficiency. The 256-way design remains an analytical projection.

## What to test

Does DistFP retain its training speedup across multiple racks when delayed workers stall shared aggregation slots?
