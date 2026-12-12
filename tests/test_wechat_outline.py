import json
import unittest
from email.message import Message
from io import BytesIO
from unittest.mock import Mock, patch

from scripts import editorial, technical_evidence


URL = "https://mp.weixin.qq.com/s?__biz=MzIwMTc4ODE0Mw==&mid=2247724314&idx=1&sn=" + "a" * 32
ITEM = {"source": "wechat-paperweekly", "url": URL, "title": "推理引擎的缓存与通信设计",
        "id": technical_evidence.evidence_id(URL), "summary": "NCCL 通过集合通信在同一个训练步骤中的多张设备之间同步本地计算得到的梯度。"}
CACHE = "推理引擎复用已有的 KV cache，避免再次计算完全相同的前缀。"
COLLECTIVE = "NCCL 通过集合通信在多张设备之间同步梯度。"
MODEL = "http://127.0.0.1:8080/v1/chat/completions"


def run(item, blocks, account="PaperWeekly", answers=None):
    page = f'<a id="js_name">{account}</a><div id="js_content">{blocks}</div>'
    prompts = []
    def respond(req, timeout):
        if req.full_url == item["url"]:
            response = BytesIO(page.encode())
            response.headers = Message()
            response.headers["Content-Type"] = "text/html; charset=utf-8"
            return response
        prompt = json.loads(req.data)["messages"][1]["content"]
        prompts.append(prompt)
        answer = ("The engine reuses the KV cache." if "KV cache" in prompt
                  else "NCCL synchronizes gradients using collective communication.")
        if answers:
            answer = answers(prompt)
        msg = json.dumps({"summary": answer})
        return BytesIO(json.dumps({"choices": [{"message": {"content": msg}}]}).encode())
    with patch.object(editorial, "build_opener", return_value=Mock(open=respond)):
        return editorial.edit(item, MODEL), prompts


class WeChatOutlineTests(unittest.TestCase):
    def test_verified_structural_paragraphs_become_distinct_cited_points(self):
        (coverage, editing), calls = run(ITEM, f'<section><p>{CACHE}</p><p>{CACHE}</p>'
                                               f'<p>{COLLECTIVE}</p><footer>{COLLECTIVE}</footer></section>')
        self.assertEqual(coverage, "Verified WeChat article text")
        self.assertEqual(len(calls), 2)
        outline = editing["outline"]
        self.assertEqual([p["heading"] for p in outline], ["KV cache", "Communication"])
        self.assertEqual(len({p["body"] for p in outline}), 2)
        self.assertTrue(all(p["source_url"] == URL for p in outline))
        technical_evidence.validate({"source_url": URL, "outline": outline})
        self.assertIn("NCCL", editing["summary"])
        self.assertNotRegex(editing["summary"], editorial.CJK)

    def test_one_paragraph_or_unverified_account_keeps_single_translation(self):
        for account, blocks, coverage in [
            ("PaperWeekly", f'<p><span>{CACHE}</span>\n<span>{COLLECTIVE}</span></p>', "Verified WeChat article text"),
            ("Another account", f'<p>{CACHE}</p><p>{COLLECTIVE}</p>', "Attributed WeChat feed excerpt"),
        ]:
            with self.subTest(coverage=coverage):
                (actual, editing), calls = run(ITEM, blocks, account)
                self.assertEqual(actual, coverage)
                self.assertNotIn("outline", editing)
                self.assertEqual(len(calls), 1)

    def test_a_rejected_translation_cannot_become_an_outline_point(self):
        def answer(prompt):
            return ("The engine reuses the KV cache." if "KV cache" in prompt
                    else "NCCL reduces the full workload to 5 ms.")
        (_, editing), _ = run(ITEM, f'<p>{CACHE}</p><p>{COLLECTIVE}</p>', answers=answer)
        self.assertNotIn("outline", editing)
        self.assertEqual(editing["summary"], "The engine reuses the KV cache.")
