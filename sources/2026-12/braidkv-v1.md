---
id: "0ea2ed74964799dd065873a2"
updated: "2026-12-11T05:00:00Z"
published: "2026-12-11T05:00:00Z"
source: "arxiv"
url: "https://arxiv.org/abs/2612.16196v1"
coverage: "论文第 2.3、3.4、5.1 节"
---

# BraidKV: Bandwidth-Demand-Aware KV Cache Placement for Agentic LLM Serving

## 这项工作解决什么问题

多轮 agent 请求常会复用很长的前缀。KV 块即使在 DRAM 或 SSD 命中，GPU 也可能在下一层开算时仍拿不到数据。BraidKV 根据每个请求能留给加载的时间安排各层存储的块数，并让写回、加载和计算彼此重叠。

## GPU 有多少时间在等 KV

作者在 H20 服务器上以 vLLM 运行 Qwen3-30B，回放 SWE 和 TraceLab 两种 agent 轨迹。动机实验中，未被计算掩盖的加载占总 prefill 时间的 23%–29%。这是优化前的等待时间占比。判断调度策略的收益还需要对照论文第 5 节的 TTFT 结果。[第 2.3 节，Motivation](https://arxiv.org/html/2612.16196v1#S2.SS3) · [第 5 节](https://arxiv.org/html/2612.16196v1#S5)

## 值得追问

如果后缀变短，同样数量的 KV 要在更短的计算窗口内到齐。可以对照论文中的前后缀长度分布，确认手头 workload 是否具备同样的重叠机会。[表 1 与实验设置](https://arxiv.org/html/2612.16196v1#S5.SS1)
