"""Select complementary technical clauses from an account-verified WeChat article."""

import re

if __package__:
    from . import wechat
else:
    import wechat


# A heading is supported by both the original clause and its English translation.
TOPICS = [(label, re.compile(pattern, re.I)) for label, pattern in (
    ("KV cache", r"KV[ -]?(?:cache|缓存)|前缀缓存|键值缓存|prefix cach"),
    ("Communication", r"集合通信|互联|通信|跨卡传输|RDMA|NCCL|NVLink|collective|communicat|interconnect"),
    ("Scheduling", r"调度|批处理|排队|scheduler|schedul|batching"),
    ("Pipeline parallelism", r"流水线|pipeline"),
    ("Parallel execution", r"并行|parallel|shard"),
    ("Expert routing", r"专家路由|路由器|MoE|expert rout"),
    ("Precision", r"量化|精度|quantiz|precision|FP8|FP4|INT8"),
    ("Kernels", r"算子|内核|kernel"),
    ("Memory and storage", r"显存|内存|卸载|持久化|memory|offload|storage"),
    ("Decoding", r"推测解码|解码|decod"),
    ("Training", r"训练|train(?:ing|ed|s)?\b"),
)]
ACTION = re.compile(r"负责|支持|划分|拆分|拆成|分层|共享|传输|编译|调度|通过|实现|复用|专攻|重用|"
                    r"组织|构建|执行|缓存|同步|流水|融合|分配|保留|回收|限制|替代|读取|写入|分片")
METRIC = re.compile(r"[％%≤≥]|\d\s*(?:倍|毫秒|ms\b|tokens?/s)", re.I)


def build(clauses, source_url, translate, failures):
    """Translate at most three distinct paragraphs. Preserve a lone validated draft."""
    selected = []
    seen = set()
    for clause in clauses:
        if not 12 <= len(clause) <= 500 or not ACTION.search(clause) or METRIC.search(clause) or wechat.ARTICLE_GATE.search(clause):
            continue
        topic = next(((label, pattern) for label, pattern in TOPICS if pattern.search(clause)), None)
        if topic and topic[0] not in seen:
            selected.append((clause, *topic))
            seen.add(topic[0])
        if len(selected) == 3:
            break
    if len(selected) < 2:
        return None

    points, drafts, summaries = [], [], set()
    for clause, heading, pattern in selected:
        try:
            draft = translate(clause)
        except failures:
            continue
        summary = draft["summary"]
        words = frozenset(re.findall(r"[a-z]+", summary.casefold()))
        # Source labels alone cannot substantiate an English claim; the translated
        # sentence must still cover that topic and add something new to the outline.
        if not pattern.search(summary) or any(len(words & old) / max(len(words | old), 1) > .7 for old in summaries):
            continue
        summaries.add(words)
        points.append({"heading": heading, "body": summary, "source_url": source_url})
        drafts.append(draft)
    if len(drafts) < 2:
        return drafts[0] if drafts else None
    # No single quoted clause substantiates the combined summary. Each point cites its source.
    return dict(drafts[0], summary=" ".join(p["body"] for p in points), outline=points, quote="")
