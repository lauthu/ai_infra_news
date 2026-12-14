---
id: "afc7a15df06818c8a945daf7"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759902"
coverage: "paper"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | Collective Communication | Distributed Training"
version: "Public repository copy"
evidence_url: "https://spcl.inf.ethz.ch/Publications/.pdf/2025_khalilov_sdr.pdf"
sha256: "b0ad93bf0cbbc8641c268bb1276bf01225c491cfe335df8df36cf3af5e2b86a6"
pages: "13"
design_page: "5"
result_page: "10"
---

# SDR-RDMA: Software-Defined Reliability Architecture for Planetary Scale RDMA Communication

[SC 2025](https://doi.org/10.1145/3712285.3759902) · [Public repository copy](https://spcl.inf.ethz.ch/Publications/.pdf/2025_khalilov_sdr.pdf)

## Bottleneck

Across datacenters, packet losses can stall dependent training collectives for multiple round trips. Sending parity avoids some retransmissions but consumes bandwidth even when a long transfer could hide recovery delays.

## Mechanism

SDR-RDMA issues a separate unreliable write for each packet directly into its destination buffer, accommodating reordered arrivals. BlueField-3 accelerator workers track packet completions in a bitmap and expose a completed chunk to host software only after every constituent packet arrives. The reliability layer can then request missing chunks or reconstruct them using parity. If losses exceed the code’s recovery capacity, the receiver waits for a fallback timeout and requests Selective Repeat for the failed submessages. Generation checks discard stale completions when message identifiers are reused. [PDF page 5](https://spcl.inf.ethz.ch/Publications/.pdf/2025_khalilov_sdr.pdf#page=5)

## Reported evidence

In Figure 13’s simulated inter-datacenter ring Allreduce, erasure coding achieved 3× to more than 6× speedup in 99.9th-percentile completion time over Selective Repeat with a three-round-trip timeout as loss increased. Separately, Figure 14 shows BlueField-3 saturating a 400 Gbit/s link with 512 KiB writes and 20 accelerator threads. Smaller writes trailed Reliable Connection writes. [PDF page 10](https://spcl.inf.ethz.ch/Publications/.pdf/2025_khalilov_sdr.pdf#page=10)

## Limits

The hardware benchmark emulated reliability by acknowledging complete buffers. The model assumes independent chunk losses and fully overlapped parity encoding, which may underestimate recovery costs under burst losses.

## What to test

Does erasure coding retain its tail-latency advantage on a four-site training ring with measured burst losses and actual encoding and recovery costs?
