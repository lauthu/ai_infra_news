---
id: "generative-recommendation"
---

# How do retrieval and decoding affect recommendation serving?

## Evidence by date

- **2026-11-17.** For fixed-length semantic IDs, static cache allocation and device-side beam selection can remove host work between steps. Check whether the comparison already includes those optimizations. [Source note](../sources/2026-11/2026-11-17-57af61cbb3f1523e1d516d0b-33f60446.md) · [Original source](https://arxiv.org/abs/2611.23339v2)

- **2026-11-24.** SIDECAR uses a bound on unexplored trie prefixes to test whether a candidate list is exact. Its stopping criterion gives a separate way to compare retrieval quality at a fixed model-pass budget. [Source note](../sources/2026-11/2026-11-24-63add52f7206b911fe23692c-55d7c5c9.md) · [Original source](https://arxiv.org/abs/2611.32855v1)

- **2026-11-24.** The vLLM-GR plugin groups beams inside a request so they can share prefix state. Its end-to-end retrieval benchmark includes returning ranked candidate IDs to the host. [Source note](../sources/2026-11/2026-11-24-e51f1d2a874386b90707e7f9-14d8795a.md) · [Original source](https://vllm.ai/blog/2026-11-24-vllm-gr-announcement)

<!-- end of generated evidence -->

## Reader notes
