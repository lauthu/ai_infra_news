---
id: "5c78dedf260d6ba3a8947f49"
updated: "2026-12-10T00:00:00Z"
published: "2026-12-10T00:00:00Z"
source: "vllm-blog"
url: "https://vllm.ai/blog/2026-12-10-zaya1.5-8b-diffusion"
coverage: "团队博客的解码机制与 Performance 小节"
---

# ZAYA1.5-8B-Diffusion on vLLM: Drafting and Verifying in One Forward Pass

## 这项工作解决什么问题

ZAYA1.5-8B-Diffusion 在同一次 forward 中验证上一组候选 token，同时起草下一组。两种用途的行使用不同 attention mask，共享对 KV cache 的读取。这个方案利用了该 checkpoint 专门训练的草稿能力。

## 并发变化后收益有多大

作者用一张 GB300、温度 1、每请求最多输出 4096 tokens，在选定的 agent 和推理 prompts 上比较同一模型的两种解码方式。相对逐 token 自回归，单 forward 自推测在 1 个请求时的输出吞吐为 2.2 倍，128 个并发请求时为 1.7 倍。一轮为每个请求处理 24 行；并发升高时这部分计算开销也随之增加。[Performance，图 4](https://vllm.ai/blog/2026-12-10-zaya1.5-8b-diffusion#performance)

## 值得追问

比较另一个工作负载时，先记录每次 forward 接受多少 token、每步耗时和并发，再判断能否获得相近的吞吐收益。
