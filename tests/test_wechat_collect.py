from datetime import date
from html import escape
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import collect
import wechat


FEED = {"id": "wechat-tencent-tech", "type": "wechat", "account": "腾讯技术工程", "biz": "MjM5ODYwMjI2MA==",
        "url": "https://primary.example/feed.xml", "fallback_url": "https://backup.example/feed.xml"}
LINK = "https://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA==&mid=2649810004&idx=1&sn=b35ba02a3ba02c7204c12a483b58e9a8"


def channel(links=(LINK,), account="腾讯技术工程", day="2026-12-04"):
    entries = "".join(
        f"<item><title>草稿模型</title><link>{escape(link)}</link><pubDate>{day}</pubDate>"
        "<description>模型测试</description><content:encoded><![CDATA[<p>投机解码。"
        + "来源内容。" * 200 + "</p>]]></content:encoded></item>" for link in links)
    return (f'<rss xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><title>{account}</title>'
            + entries + "</channel></rss>").encode()


class Response(io.BytesIO):
    def __init__(self, xml, url):
        super().__init__(xml)
        self.url = url
        self.headers = {"ETag": '"first"'}


class WeChatCollectorTests(unittest.TestCase):
    def test_public_originals_and_legacy_ids(self):
        encoded = LINK.replace("==", "%3D%3D")
        shuffled = LINK.replace("__biz=MjM5ODYwMjI2MA==&mid=2649810004", "mid=2649810004&__biz=MjM5ODYwMjI2MA==")
        for url in (LINK, encoded, shuffled, LINK + "&scene=1&pass_ticket=sensitive#share"):
            self.assertEqual(wechat.canonical_article(url), LINK)
            self.assertEqual(wechat.article_biz(url), FEED["biz"])
        legacy = ("https://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA%3D%3D&idx=1&mid=2649810004"
                  "&sn=b35ba02a3ba02c7204c12a483b58e9a8")
        self.assertEqual(collect.item("inbox", "Article", LINK, "", "", "")["id"],
                         hashlib.sha256(legacy.encode()).hexdigest()[:24])
        self.assertEqual(wechat.canonical_article("https://mp.weixin.qq.com/s/sample_slug?pass_ticket=token"),
                         "https://mp.weixin.qq.com/s/sample_slug")
        for url in (LINK.replace("https:", "http:"), LINK.replace(".com/", ".com.evil/"), LINK.replace(".com/", ".com:443/"),
                    LINK.replace("mp.weixin.", "user@mp.weixin."), LINK.replace("idx=1", "idx=-1"), LINK + "&sn=0",
                    LINK.replace("MjM5ODYwMjI2MA==", "invalid"), LINK.replace("&mid=", "&other="),
                    LINK.replace("/s?", "/mp/profile?"), LINK.replace("sn=b", "sn=ZZ")):
            with self.subTest(url=url):
                self.assertIsNone(wechat.canonical_article(url))

    def test_channel_account_date_and_bounded_excerpt(self):
        entry, = collect.parse_feed(channel([LINK + "&pass_ticket=discard"]), FEED["id"], FEED["url"], FEED)
        self.assertEqual(entry["url"], LINK)
        self.assertEqual(entry["source"], FEED["id"])
        self.assertEqual(entry["published"], "2026-12-03T16:00:00Z")
        self.assertIn("投机解码", entry["summary"])
        self.assertLessEqual(len(entry["summary"]), 640)
        raw = collect.ET.fromstring(channel()).find("channel/item")
        encoded = raw.find("{*}encoded")
        encoded.text = "<p>微信公众号 2026-12-04 18:01 广东</p><p>跳转微信打开 投机解码机制介绍。</p>"
        self.assertEqual(collect.wechat_excerpt(raw, "单行导读"), "投机解码机制介绍。")
        encoded.text = "<p>环境异常，需要验证后继续访问。</p>"
        self.assertEqual(collect.wechat_excerpt(raw, "有效简介"), "有效简介")
        self.assertEqual(collect.wechat_excerpt(raw, "访问过于频繁"), "")
        short = channel(["https://mp.weixin.qq.com/s/short"])
        verified = short.replace(b"</link>", f"</link><guid>{escape(LINK)}</guid>".encode())
        same, = collect.parse_feed(verified, FEED["id"], FEED["url"], FEED)
        self.assertEqual((same["id"], same["url"]), (entry["id"], entry["url"]))
        for bad in (channel(account="他人账号"), channel([]), channel(day="tomorrow"),
                    channel([LINK, LINK.replace(FEED["biz"], "MzA3MzI4MjgzMw==")]),
                    verified.replace(b"<guid>", b'<guid isPermaLink="false">'),
                    channel(["https://mp.weixin.qq.com/s/short"]), channel(["https://example.net/one"])):
            with self.assertRaises(ValueError):
                collect.parse_feed(bad, FEED["id"], FEED["url"], FEED)

    def test_transport_fallback_does_not_forward_validators_or_change_source(self):
        seen = []
        cached = {"url": FEED["url"], "etag": '"primary"', "modified": None}
        def opener(req, timeout):
            seen.append((req.full_url, req.get_header("If-none-match")))
            if req.full_url == FEED["url"]:
                raise TimeoutError()
            return Response(channel(), req.full_url)
        with patch.object(collect, "urlopen", opener):
            rows, etag, modified = collect.fetch(FEED, cached)
        self.assertEqual(seen, [(FEED["url"], '"primary"'), (FEED["fallback_url"], None)])
        self.assertEqual((rows[0]["source"], etag, modified), (FEED["id"], None, None))
        with patch.object(collect, "urlopen", side_effect=HTTPError(FEED["url"], 304, "Same", {}, None)):
            self.assertEqual(collect.fetch(FEED, cached), ([], '"primary"', None))

    def test_invalid_refresh_preserves_articles_success_and_conditional_cache(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            (root / "config/feeds.json").write_text(json.dumps([FEED]))
            with patch.object(collect, "urlopen", return_value=Response(channel(), FEED["url"])):
                self.assertEqual(collect.run(root, date(2026, 12, 11)), 0)
            db = sqlite3.connect(root / ".state/news.sqlite3")
            self.addCleanup(db.close)
            prior = db.execute("SELECT last_success,etag FROM feed_state").fetchone()
            with patch.object(collect, "urlopen", return_value=Response(channel([]), FEED["url"])) as opener:
                self.assertEqual(collect.run(root, date(2026, 12, 11)), 1)
                self.assertEqual(opener.call_count, 1)
            self.assertEqual(db.execute("SELECT url,source FROM items").fetchall(), [(LINK, FEED["id"])])
            self.assertEqual(db.execute("SELECT last_success,etag FROM feed_state").fetchone(), prior)
            self.assertIn("no articles", db.execute("SELECT error FROM feed_state").fetchone()[0])

    def test_only_wechat_preview_collection_does_not_fetch_other_feeds_or_inbox(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            (root / "config/feeds.json").write_text(json.dumps([FEED, {"id": "blog", "url": "https://other.example/"}]))
            with patch.object(collect, "urlopen", return_value=Response(channel(), FEED["url"])) as opener, \
                 patch.object(collect, "read_inbox", side_effect=AssertionError):
                self.assertEqual(collect.run(root, date(2026, 12, 11), wechat_only=True), 0)
            self.assertEqual([c.args[0].full_url for c in opener.call_args_list], [FEED["url"]])


if __name__ == "__main__":
    unittest.main()
