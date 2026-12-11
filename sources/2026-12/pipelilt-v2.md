---
id: "5007899b8645c5f530509321"
updated: "2026-12-11T05:00:00Z"
published: "2026-12-11T05:00:00Z"
source: "arxiv"
url: "https://arxiv.org/abs/2611.36722v2"
coverage: "论文第 4、6.1–6.2 节"
---

# PipeLilt: Reducing Bubbles in Pipeline-Parallel LLM Serving

## 这项工作解决什么问题

流水线各级的执行时间不均衡时，prefill 切块和 speculative decoding 的草稿长度都会改变后续级的等待时间。PipeLilt 离线决定每级分配哪些模型层，在线选择 prefill chunk 和 draft length。

## 吞吐比较要读哪条基线

作者在配有八张 RTX PRO 6000 Blackwell Server Edition、使用 PCIe 5.0 的单机上回放 OpenSWE 会话。两种 BF16 模型 Qwen3.8-27B 和 Qwen3.5-122B-A10B 分别用两级、四级流水线。在 prefill 与 decode 共置时，相对 vLLM，两者有效输出 token 吞吐分别提高 19.4% 和 32.6%。切换到论文中带离线分层的 H&A 基线，增幅范围收窄为 4.0%–14.2%。以上为作者实验。[第 6 节，实验设置与图 2](https://arxiv.org/html/2611.36722v2#S6)

## 值得追问

如果用不同互联或换成短请求，原先耗在级间等待的时间还有多少？可以先读第 3 节的空档分解，再比较相同工作负载下的各级时间。[第 3 节](https://arxiv.org/html/2611.36722v2#S3)
