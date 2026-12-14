---
id: "ee1c83c6c780160eb1c8d0b3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/47a89cb212e0607d773e6d2b380e1131-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/47a89cb212e0607d773e6d2b380e1131-Paper-Conference.pdf"
sha256: "22b1b6e6a3b0807ae4553c88cf7b24e7bbc30b8790ea2d737fac6d25982777c7"
pages: "26"
design_page: "6"
result_page: "10"
---

# DefensiveKV: Taming the Fragility of KV Cache Eviction in LLM Inference

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/47a89cb212e0607d773e6d2b380e1131-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/47a89cb212e0607d773e6d2b380e1131-Paper-Conference.pdf)

## Bottleneck

Long-context inference requires increasingly large key-value caches. Eviction based on average historical attention can discard entries that matter intensely but infrequently, causing abrupt quality losses when generation returns to those entries.

## Mechanism

DefensiveKV preserves the latest 32 tokens and uses their queries to compute pooled attention scores for older entries. It takes each entry’s maximum observed score, including across query heads sharing a cache group. To compensate for rare events missed by the observation window, it raises scores below the head’s average maximum to that average. It then scales scores by projected value norms and retains the highest-ranked entries within each layer. Layer-DefensiveKV normalizes those norms across layers and selects entries jointly, giving more capacity to layers with more high-risk entries. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/47a89cb212e0607d773e6d2b380e1131-Paper-Conference.pdf#page=6)

## Reported evidence

Table 3 reports mean LongBench scores of 46.68 for DefensiveKV, 48.01 for Layer-DefensiveKV and 43.88 for CriticalKV on Llama-3.1-8B-Instruct with a 20% cache and 32-token window. Quality-test hardware is unspecified. Section 4.5 separately reports nearly identical decoding latency for DefensiveKV and CriticalKV on an 80 GB A100 at 128K context and batch size one, approximately 28 ms versus 81 ms with full caching. [PDF page 10](https://proceedings.iclr.cc/paper_files/paper/2026/file/47a89cb212e0607d773e6d2b380e1131-Paper-Conference.pdf#page=10)

## Limits

The head-level correction cannot identify which unobserved entry will become important. Both variants trail CriticalKV on PassageCount in Table 2.

## What to test

Does DefensiveKV retain its advantage when follow-up questions depend on passages receiving negligible attention throughout the observation window?
