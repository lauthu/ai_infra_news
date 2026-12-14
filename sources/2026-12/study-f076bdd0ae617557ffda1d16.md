---
id: "f076bdd0ae617557ffda1d16"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/cbc4ab80cd77aa0eb87da062fbcddb46-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/cbc4ab80cd77aa0eb87da062fbcddb46-Paper-Conference.pdf"
sha256: "e1e80a85a2109b238fdf58ab6b153ba20b8b23608e1464c1ea7d3b71fdc01dcb"
pages: "13"
design_page: "8"
result_page: "9"
---

# Beat the long tail: Distribution-Aware Speculative Decoding for RL Training

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/cbc4ab80cd77aa0eb87da062fbcddb46-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/cbc4ab80cd77aa0eb87da062fbcddb46-Paper-Conference.pdf)

## Bottleneck

Synchronous reinforcement learning waits for every rollout before updating the policy. As short responses finish, a few long trajectories determine step duration while other GPUs sit idle. Uniform speculation adds verification work to requests that cannot shorten the critical path.

## Mechanism

DAS maintains a suffix tree for each problem over a sliding window of recent rollouts. Refreshing the tree removes stale continuations as the policy evolves. The drafter finds the longest matching context and proposes several tokens for the current policy to verify in parallel. Historical lengths determine an initial budget class. Short requests skip speculation, while long requests receive twice the medium budget. During generation, DAS promotes a short request when its estimated probability of remaining short falls below 0.4. It promotes a medium request when the probability of being long exceeds 0.6. [PDF page 8](https://proceedings.mlsys.org/paper_files/paper/2026/file/cbc4ab80cd77aa0eb87da062fbcddb46-Paper-Conference.pdf#page=8)

## Reported evidence

Figure 11 reports roughly 25% less wall-clock rollout time than VeRL for Qwen3-8B on DeepCoder using two eight-H100 nodes and eight samples per question. Figure 10 reports over 50% less rollout time for DeepSeek-R1-Distill-Qwen-7B on DSR-sub using eight H100s. Rewards closely tracked VeRL in both experiments. [PDF page 9](https://proceedings.mlsys.org/paper_files/paper/2026/file/cbc4ab80cd77aa0eb87da062fbcddb46-Paper-Conference.pdf#page=9)

## Limits

Measurements exclude history warmup and cover rollout time alone. Limited prompt reuse can reduce draft acceptance, and short generations may incur verification costs without saving forward passes.

## What to test

At what prompt reuse rate does DAS stop reducing total training time to a fixed reward when warmup and index construction are included?
