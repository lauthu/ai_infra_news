from email.message import Message
from io import BytesIO
import unittest
from unittest.mock import Mock, patch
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


if __name__ == "__main__":
    unittest.main()
