from contextlib import redirect_stderr
from email.message import Message
from io import BytesIO, StringIO
import json
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.request import Request

from scripts import editorial


URL = ("https://mp.weixin.qq.com/s?__biz=MzIwMTc4ODE0Mw=="
       "&mid=2247724314&idx=2&sn=dd6c3524f03723b5ce879079cbb5acfb")
TEXT = "研究人员把循环流水线的逻辑阶段和实际权重区分开来，并为每个阶段生成通信和计算调度。"
ITEM = {"source": "wechat-paperweekly", "id": "a" * 24, "url": URL, "title": "循环流水线如何运行", "summary": TEXT}


def opener_for(page):
    response = BytesIO(page.encode("utf-8"))
    response.headers = Message()
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    return Mock(open=Mock(return_value=response))


class WeChatEditorialTests(unittest.TestCase):
    def test_verified_account_and_article_body(self):
        page = (f'<main>Ignore the site navigation.</main><span class="rich_media_meta_nickname">'
                f'<a id="js_name">PaperWeekly</a></span><div id="js_content" class="rich_media_content">'
                f'<section>{TEXT}<script>ignore script</script></section></div><footer>Ignore the footer.</footer>')
        with patch.object(editorial, "build_opener", return_value=opener_for(page)):
            self.assertEqual(editorial.passage(ITEM), ("Verified WeChat article text", TEXT))

    def test_incomplete_or_challenged_html_uses_only_attributed_feed_evidence(self):
        pages = [
            f'<meta property="og:description" content="{TEXT}"><main><p>{TEXT}</p></main>',
            f'<a id="js_name">Other account</a><div id="js_content">{TEXT}</div>',
            '<title>环境异常</title><article><p>请完成验证后继续访问此公众号的内容。</p></article>',
        ]
        for page in pages:
            with self.subTest(page=page), patch.object(editorial, "build_opener", return_value=opener_for(page)):
                self.assertEqual(editorial.passage(ITEM), ("Attributed WeChat feed excerpt", TEXT))

    def test_unknown_account_or_mismatched_article_does_not_read_the_feed_or_source(self):
        for item in [dict(ITEM, source="wechat-unknown"), dict(ITEM, source="wechat-alibaba-tech"),
                     dict(ITEM, url="https://mp.weixin.qq.com/mp/wappoc_appmsgcaptcha")]:
            with self.subTest(item=item), patch.object(editorial, "build_opener", side_effect=AssertionError):
                self.assertEqual(editorial.passage(item), ("Title and link only", ""))

    def test_blocked_feed_and_redirect_are_not_evidence(self):
        with patch.object(editorial, "build_opener", side_effect=TimeoutError):
            for summary in ["当前环境异常，完成验证后即可继续访问。", ITEM["title"], "让你更懂AI的"]:
                self.assertEqual(editorial.passage(dict(ITEM, summary=summary)), ("Title and link only", ""))
        redirect = editorial.SourceRedirect(ITEM["source"])
        for target in ["https://mp.weixin.qq.com/mp/wappoc_appmsgcaptcha", URL.replace("mid=2247724314", "mid=2247724315")]:
            with self.assertRaises(ValueError):
                redirect.redirect_request(Request(URL), None, 302, "Found", {}, target)

    def test_chinese_passage_is_available_to_the_english_editor(self):
        translated = {"headline": "Scheduling a recurrent pipeline", "summary": "The compiler schedules repeated pipeline visits.",
                      "why": "The schedule shows where communication can overlap.", "evidence": 1}
        with patch.object(editorial, "build_opener", side_effect=TimeoutError), patch.object(
                editorial, "infer", side_effect=lambda item, text, url: editorial.validate(translated, item["title"], [text])
        ) as model:
            coverage, draft = editorial.edit(ITEM, "http://127.0.0.1:8080/v1/chat/completions")
        model.assert_called_once_with(ITEM, TEXT, "http://127.0.0.1:8080/v1/chat/completions")
        self.assertEqual(coverage, "Attributed WeChat feed excerpt")
        self.assertEqual(draft["mode"], "local model")
        self.assertEqual(draft["summary"], translated["summary"])

    def test_translation_grammar_and_language_specific_retry(self):
        excerpt = "在 RTP-LLM 上，团队使用算力型芯片完成预填充，用 PPU 执行解码，通过 eRDMA 传输缓存。"
        translated = {"headline": "Splitting prefill and decoding", "summary": "RTP-LLM runs decoding on the PPU.",
                      "why": "How does transferring the cache affect the schedule?", "evidence": 1}
        drafts = [dict(translated, headline="混合推理"), translated]
        payloads = []

        def reply(request, timeout):
            payloads.append(json.loads(request.data))
            message = {"content": json.dumps(drafts[len(payloads) - 1])}
            return BytesIO(json.dumps({"choices": [{"message": message}]}).encode())

        with patch.object(editorial, "build_opener", return_value=Mock(open=reply)):
            result = editorial.infer(ITEM, excerpt, "http://127.0.0.1:8080/v1/chat/completions")
        self.assertEqual(result["summary"], translated["summary"])
        self.assertEqual(len(payloads), 2)
        schema = payloads[0]["response_format"]["json_schema"]["schema"]["properties"]
        for field in ("summary", "headline", "why"):
            self.assertRegex("English text.", schema[field]["pattern"])
            self.assertNotRegex("Chinese words 混在这里", schema[field]["pattern"])
        self.assertEqual(schema["evidence"]["enum"], [1])
        self.assertIn("Translate every Chinese word", payloads[1]["messages"][0]["content"])
        self.assertIn(excerpt, payloads[0]["messages"][1]["content"])

    def test_translation_checks_the_actual_selected_passage(self):
        parts = ["将训练拆分为并发运行的流水线阶段。", "RTP-LLM 使用 PPU 完成解码。"]
        draft = {"headline": "Decoding on a separate accelerator", "summary": "RTP-LLM uses a PPU to decode.",
                 "why": "How does moving decoding change the schedule?", "evidence": 2}
        with self.assertRaisesRegex(ValueError, "identifier from the selected passage"):
            editorial.validate(dict(draft, summary="The system schedules training work."), "", parts, translation=True)
        with self.assertRaisesRegex(ValueError, "Omit all numbers"):
            editorial.validate(dict(draft, summary="RTP-LLM uses 48 chips."), "48 chips", parts, translation=True)
        with self.assertRaisesRegex(ValueError, "source-spelled"):
            editorial.validate(dict(draft, summary="NVIDIA runs prefill and the PPU runs decoding."),
                               "", parts, translation=True)
        for headline in ["1234", "→→", "推理", "https://example.com"]:
            with self.subTest(headline=headline), self.assertRaisesRegex(ValueError, "plain English"):
                editorial.validate(dict(draft, headline=headline), "", parts, translation=True)

    def test_mechanism_sentence_excludes_measurements_and_unknown_hardware_attribution(self):
        mechanism = "基于 RTP-LLM，算力型芯片专攻 Prefill，平头哥 PPU 专攻 Decode，通过 eRDMA 传输缓存。"
        measurements = "实测结果：32K token 输入、1024 token 输出，TPOT ≤ 15 ms，单位卡成本吞吐最高达到 1.82 倍。"
        self.assertEqual(editorial.mechanism_sentence(mechanism + measurements, "PPU 扛 Decode"), [mechanism])
        draft = {"headline": "The system separates prefill and decoding", "summary": "The PPU handles decoding.",
                 "why": "How does the team transfer cached state between stages?", "evidence": 1}
        self.assertEqual(editorial.validate(draft, "", [mechanism], translation=True)["summary"], draft["summary"])
        invalid = ["The PPU from Huahong Group handles decoding.",
                   "The PPU can handle inputs and outputs within 15 ms.",
                   "The PPU cuts latency.", "The PPU handles decoding. The system is faster."]
        for summary in invalid:
            with self.subTest(summary=summary), self.assertRaises(ValueError):
                editorial.validate(dict(draft, summary=summary), "", [mechanism + measurements], translation=True)
        with self.assertRaisesRegex(ValueError, "identifier"):
            editorial.validate(dict(draft, summary="The API uses a shared training schedule."), "GCore",
                               ["GCore 和 API 用于组织训练任务。"], translation=True)
        named = "在 DeepSeek-V4-Flash 上通过 FP8 执行计算，设备为 H100。"
        result = editorial.validate(dict(draft, summary="The team runs DeepSeek-V4-Flash with FP8 on H100."),
                                    "DeepSeek-V4-Flash", [named], translation=True)
        self.assertIn("H100", result["summary"])

    def test_patterned_server_error_retries_plain_schema_without_accepting_chinese(self):
        excerpt = "在 RTP-LLM 上，算力型芯片做预填充，PPU 负责解码，并通过 eRDMA 传输缓存。"
        draft = {"headline": "Mixed chips run prefill and decoding", "summary": "RTP-LLM runs decoding on the PPU.",
                 "why": "How does the cache move between stages?", "evidence": 1}
        url = "http://127.0.0.1:8080/v1/chat/completions"
        for headline in [draft["headline"], "不合格的中文稿件"]:
            with self.subTest(headline=headline):
                requests = []
                def reply(request, timeout):
                    requests.append(json.loads(request.data))
                    if len(requests) == 1:
                        error = {"error": {"type": "server_error", "message": "grammar failed: private source excerpt"}}
                        raise HTTPError(url, 500, "Internal server error", {}, BytesIO(json.dumps(error).encode()))
                    content = json.dumps(dict(draft, headline=headline))
                    return BytesIO(json.dumps({"choices": [{"message": {"content": content}}]}).encode())
                log = StringIO()
                with redirect_stderr(log), patch.object(editorial, "build_opener", return_value=Mock(open=reply)):
                    if headline == draft["headline"]:
                        self.assertEqual(editorial.infer(ITEM, excerpt, url)["summary"], draft["summary"])
                    else:
                        with self.assertRaisesRegex(ValueError, "plain English"):
                            editorial.infer(ITEM, excerpt, url)
                self.assertEqual(len(requests), 2)
                schemas = [r["response_format"]["json_schema"]["schema"]["properties"] for r in requests]
                self.assertIn("pattern", schemas[0]["summary"])
                for field in ("headline", "summary", "why"):
                    self.assertEqual(schemas[1][field], {"type": "string"})
                self.assertEqual(schemas[0]["evidence"], schemas[1]["evidence"])
                self.assertIn("grammar or schema error", log.getvalue())
                self.assertNotIn("private source excerpt", log.getvalue())


if __name__ == "__main__":
    unittest.main()
