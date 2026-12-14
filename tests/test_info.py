from contextlib import redirect_stderr
from html import unescape
import io
import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import urlsplit

from scripts import build_pages as pages, edition


DAY = "2026-12-11"
CARD = "sources/2026-12/source-note.md"
QUERY = 'submittedDate:[202611111600 TO 202612111559] AND (ti:"KV cache" OR cat:cs.DC)'
PAPER = "https://arxiv.org/abs/2612.16206v1"
BIZ = "MjM5ODYwMjI2MA=="


def article(biz, mid):
    return f"https://mp.weixin.qq.com/s?__biz={biz}&mid={mid}&idx=1&sn={'a' * 32}"


def daily_item(url, headline, published, source="wechat-tencent-tech"):
    item = {"id": pages.evidence_id(url), "published": published, "updated": published, "url": url,
            "source": source, "title": "原始文章标题"}
    draft = {"headline": headline, "summary": "The article describes the training setup.",
             "why": "Examine the communication schedule.", "quote": "", "mode": "editorial review"}
    _, block = edition.make_entry(item, draft, "Verified WeChat article text", CARD)
    return block


def headings(fragment):
    """Return the markup under each heading, independent of its text or HTML attributes."""
    matches = list(re.finditer(r"<h3\b[^>]*>(.*?)</h3>", fragment, re.S))
    return [(unescape(re.sub(r"<[^>]+>", "", m[1])), fragment[m.end():matches[i + 1].start()
             if i + 1 < len(matches) else len(fragment)]) for i, m in enumerate(matches)]


class InfoTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.root, self.site = base / "repo", base / "public"
        self.config = self.root / "config"
        self.config.mkdir(parents=True)
        self.digests = self.root / "digests"
        self.digests.mkdir()
        self.new = article(BIZ, 117)
        self.old = article(BIZ, 109)
        self.alibaba = article("Mzg4NTczNzg2OA==", 110)
        self.feeds = [
            {"id": "arxiv", "url": "https://rss.arxiv.org/rss/cs.DC+cs.IR"},
            {"id": "wechat-tencent-tech", "type": "wechat", "biz": BIZ,
             "name": "Tencent Engineering", "account": "腾讯技术工程", "url": "https://rss.example.org/tencent.xml"},
            {"id": "wechat-alibaba-tech", "type": "wechat", "biz": "Mzg4NTczNzg2OA==",
             "name": "Alibaba Technology", "account": "阿里技术", "url": "https://rss.example.org/alibaba.xml"},
            {"id": "wechat-paperweekly", "type": "wechat", "biz": "MzIwMTc4ODE0Mw==",
             "name": "PaperWeekly", "account": "PaperWeekly", "url": "https://rss.example.org/papers.xml"}]
        (self.config / "feeds.json").write_text(json.dumps(self.feeds))
        (self.config / "interests.json").write_text(json.dumps({
            "lookback_days": 7, "topics": {"Serving schedules": ["batch merging", "推理调度"]}}))
        regular = (daily_item(self.new, "Training over slower links", "2026-12-06T16:40:00Z")
                   + "\n" + daily_item(self.alibaba, "Reducing cold starts", "2026-12-04T02:00:00Z", "wechat-alibaba-tech"))
        (self.digests / f"{DAY}.md").write_text(f"# AI infrastructure reading brief · {DAY}\n\n" + regular)
        old_item = (f"## November collective scheduling\n\nPublished 2026-11-22\n\nA comparison of schedules.\n\n"
                    f"Review the setup. [Source note](../{CARD}) · [Original source]({self.old})\n")
        duplicate = (f"## Training link study revisited\n\nPublished 2026-12-07\n\nA dated review.\n\n"
                     f"Inspect the timeline. [Source note](../{CARD}) · [Original source]({self.new}&scene=21)\n")
        (self.digests / f"{DAY}.retrospective.md").write_text(
            f"# AI infrastructure retrospective · 2026-11-12 to {DAY}\n\n"
            f"**Scope** — Historical source selection.\n\n**arXiv query** — Historical systems search · `{QUERY}`\n\n"
            + old_item + "\n" + duplicate)

    def build(self):
        pages.build(self.root, self.site)
        return (self.site / "info/index.html").read_text()

    def test_configured_search_terms_and_labeled_retrospective_queries(self):
        info = unescape(self.build())
        for term in ["cs.DC", "cs.IR", "Serving schedules", "batch merging", "推理调度",
                     "Historical systems search", QUERY]:
            with self.subTest(term=term):
                self.assertIn(term, info)
        self.assertNotIn("cs.PF", info)
        self.assertRegex(re.sub("<[^>]+>", "", info), r"\b7 (?:Shanghai )?calendar days\b")
        index = json.loads((self.site / "index.json").read_text())
        self.assertEqual(index["retrospectives"][0]["arxiv_queries"], [
            {"label": "Historical systems search", "query": QUERY}])

    def test_articles_grouped_and_deduplicated_with_publication_dates_and_working_links(self):
        info = unescape(self.build()).split('id="wechat"', 1)[1]
        sections = headings(info)
        tencent, = [body for name, body in sections if "腾讯技术工程" in name]
        alibaba, = [body for name, body in sections if "阿里技术" in name]
        empty, = [body for name, body in sections if name == "PaperWeekly"]
        self.assertNotIn(self.alibaba, tencent)
        self.assertNotIn(self.new, alibaba)
        self.assertIn("2026-12-04", alibaba)
        self.assertIn(self.alibaba, alibaba)
        self.assertRegex(empty, "(?i)no .*articles")
        self.assertNotIn("mp.weixin.qq.com", empty)
        rows = re.findall(r"<li\b[^>]*>(.*?)</li>", tencent, re.S)
        self.assertEqual(len(rows), 2)
        for row, url, day in zip(rows, [self.new, self.old], ["2026-12-07", "2026-11-22"]):
            links = re.findall(r'<a\b[^>]*href="([^"]+)"', row)
            self.assertEqual([href for href in links if href.startswith("https://")], [url])
            self.assertIn(day, row)
            internal, = [urlsplit(href) for href in links if href.startswith("../")]
            destination = self.site / "info" / internal.path / "index.html"
            self.assertTrue(destination.is_file())
            self.assertEqual(internal.fragment, "item-" + pages.evidence_id(url))
            self.assertIn(f'id="{internal.fragment}"', destination.read_text())

    def test_ordinary_daily_entry_point_and_untrusted_article_urls(self):
        path = self.digests / f"{DAY}.md"
        with path.open("a") as fp:
            for url in [self.feeds[1]["url"], "https://outside.example.org/s/article",
                        "https://mp.weixin.qq.com/mp/wappoc_appmsgcaptcha", PAPER]:
                # Even a WeChat trailer cannot turn a feed, verification page or unrelated work into a WeChat article.
                fp.write(f"\n## Mislabelled source entry\n\nA report on schedules.\n\nRead the comparison. "
                         f"*WeChat; attributed wechat feed excerpt; local model.* [Source note](../{CARD}) "
                         f"· [Original source]({url})\n")
        with redirect_stderr(io.StringIO()):
            info = unescape(self.build())
        for page, prefix in [(self.site / "index.html", ""), (self.site / DAY / "index.html", "../")]:
            contents = unescape(page.read_text())
            self.assertIn(f'href="{prefix}info/"', contents)
            self.assertIn("Training over slower links", contents)
            self.assertNotIn("November collective scheduling", contents)
        articles = info.split('id="wechat"', 1)[1]
        for url in [PAPER, self.feeds[1]["url"], "outside.example.org", "wappoc_appmsgcaptcha"]:
            self.assertNotIn(url, articles)

    def test_bound_card_links_for_daily_and_retrospective_without_copying_card_text(self):
        cases = [(f"{DAY}.md", self.new, DAY), (f"{DAY}.retrospective.md", self.old, "2026-11-22")]
        expected = {}
        for name, url, day in cases:
            key = pages.evidence_id(url)
            relative = f"sources/{day[:7]}/{day}-{key}-0fdc213a.md"
            card = self.root / relative
            card.parent.mkdir(parents=True, exist_ok=True)
            card.write_text("This sentence exists only in the card body.")
            digest = self.digests / name
            digest.write_text(digest.read_text().replace(CARD, relative, 1))
            expected[url] = "https://github.com/lauthu/ai_infra_news/blob/main/" + relative

        info = unescape(self.build())
        records = json.loads((self.site / "index.json").read_text())["items"]
        linked = {r["original_url"]: r["source_card_url"] for r in records if "source_card_url" in r}
        self.assertEqual(linked, expected)
        for destination in expected.values():
            self.assertIn(f'href="{destination}" rel="external noreferrer">Source card</a>', info)
        self.assertNotIn("This sentence exists only in the card body.", info + str(records))
        self.assertNotIn(CARD, info + str(records))

    def test_unreviewed_daily_occurrence_keeps_previous_review_on_home_and_info(self):
        daily = self.digests / f"{DAY}.md"
        daily.write_text(daily.read_text().replace("editorial review", "local model"))
        info = self.build()
        for html in (info, (self.site / "index.html").read_text()):
            self.assertIn("Training link study revisited", html)
            self.assertNotIn("Training over slower links", html)
        self.assertIn("Training over slower links", (self.site / DAY / "index.html").read_text())

    def test_deduplication_keeps_the_card_bound_to_its_own_appearance(self):
        # The daily entry supersedes a retrospective entry with an older card.
        key = pages.evidence_id(self.new)
        older = f"sources/2026-12/2026-12-07-{key}-0fdc213a.md"
        path = self.root / older
        path.parent.mkdir(parents=True)
        path.write_text("Earlier source revision.")
        review = self.digests / f"{DAY}.retrospective.md"
        review.write_text(review.read_text().replace(CARD + ") · [Original source](" + self.new,
                                                     older + ") · [Original source](" + self.new))
        info = self.build()
        self.assertIn("Training over slower links", info)
        self.assertNotIn(older, info)
        self.assertIn(older, (self.site / "index.json").read_text())

    def test_unrelated_missing_and_redirected_files_cannot_be_source_cards(self):
        key = pages.evidence_id(self.new)
        month = self.root / "sources" / "2026-12"
        month.mkdir(parents=True)
        secret = self.root / "private.md"
        secret.write_text("Internal annotations")
        for filename in (f"2026-11-04-{key}-1234abcd.md", f"2026-12-32-{key}-1234abcd.md",
                         f"2026-12-04-{pages.evidence_id(self.old)}-1234abcd.md",
                         f"2026-12-04-{key}-not-a-revision.md", "private-note.md"):
            with self.subTest(filename=filename):
                candidate = month / filename
                candidate.write_text("A regular file")
                self.assertIsNone(pages.source_card_url(self.root, candidate.relative_to(self.root).as_posix(), key))
        card = month / f"{DAY}-{key}-1234abcd.md"
        name = card.relative_to(self.root).as_posix()
        for unsafe in [name, "../" + name, "https://outside.example/" + name, "private.md"]:
            self.assertIsNone(pages.source_card_url(self.root, unsafe, key))
        card.symlink_to(secret)
        self.assertIsNone(pages.source_card_url(self.root, name, key))
        card.unlink()
        os.link(secret, card)
        self.assertIsNone(pages.source_card_url(self.root, name, key))
        card.unlink()
        real = self.root / "relocated"
        month.rename(real)
        (real / card.name).write_text("A regular file at a different path")
        month.symlink_to(real, target_is_directory=True)
        self.assertIsNone(pages.source_card_url(self.root, name, key))

    def test_preview_with_only_feed_settings_can_render_the_info_page(self):
        (self.config / "interests.json").unlink()
        info = self.build()
        self.assertIn("cs.DC", info)
        self.assertNotIn("None", info)
        self.assertIn("Historical systems search", info)


if __name__ == "__main__":
    unittest.main()
