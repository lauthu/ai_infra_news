---
id: "6959f6da0b0f8eccd015858f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3750480"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | Collective Communication"
version: "Public repository copy"
evidence_url: "https://gaoxiong.site/files/sigcomm25-dcp.pdf"
sha256: "07d597afe0fe5c896541edeb99d77ed6ec16346771c2264254b7798c3707dcad"
pages: "14"
design_page: "5"
result_page: "9"
---

# Revisiting RDMA Reliability for Lossy Fabrics

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3750480) · [Public repository copy](https://gaoxiong.site/files/sigcomm25-dcp.pdf)

## Bottleneck

Selective-repeat RDMA can mistake packet reordering under multipath routing for loss, generating unnecessary retransmissions. Lost final packets and repeated losses can instead require timeouts. Both effects delay synchronized collectives whose completion depends on the slowest flow.

## Mechanism

DCP switches trim payloads when an outgoing data queue exceeds a threshold and prioritize the remaining headers through weighted round robin. The receiver returns each header so the sender can queue the identified packet for retransmission under congestion control. Extended headers let receivers place reordered payloads directly into application memory. Assuming exactly one delivered copy per packet, receivers count arrivals per message and release completions in order. If a control header disappears, a timeout triggers replay of the oldest unacknowledged message. A new retry number resets the receiver's counter to avoid combining attempts. [PDF page 5](https://gaoxiong.site/files/sigcomm25-dcp.pdf#page=5)

## Reported evidence

Figure 12 measures four simultaneous groups of four adapters on a two-switch 100 Gbps testbed. FPGA-based DCP with adaptive routing reduced job completion time by up to 33% for AllReduce and up to 42% for AllToAll against Mellanox ConnectX-5 with equal-cost multipath routing. The hardware benchmark's message size is unspecified. [PDF page 9](https://gaoxiong.site/files/sigcomm25-dcp.pdf#page=9)

## Limits

The hardware comparison changes routing and transport together. In simulation without congestion control, repeated retransmissions gave DCP the worst 99th-percentile flow completion slowdown under 128-to-1 incast.

## What to test

With identical adaptive routing and congestion control, does DCP still outperform IRN on 99th-percentile AllToAll completion time during synchronized bursts?
