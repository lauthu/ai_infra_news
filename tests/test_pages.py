from contextlib import redirect_stderr
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from scripts import build_pages as pages
from scripts import check, query, technical_evidence


DAY = "2026-12-11"
ORIGINAL = "https://arxiv.org/abs/2612.16206v1"
TAG = "*arXiv; publisher abstract; local model.*"
PRIVATE_CARD = "../sources/2026-12/private-identifier.md"


def item(title="A safe & useful result", summary="KV cache reuse saves work.", why="Read the evidence.",
         url=ORIGINAL):
    return (f"## {title}\n\n{summary}\n\n{why} {TAG} "
            f"[Source note]({PRIVATE_CARD}) · [Original source]({url})\n")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.destinations = []

    def handle_starttag(self, tag, attrs):
        for key, val in attrs:
            if key in {"src", "href"}:
                self.destinations.append((tag, val))


class PagesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / "repository"
        self.digests = self.root / "digests"
        self.digests.mkdir(parents=True)
        self.output = self.base / "public"
        self.daily = self.digests / (DAY + ".md")
        self.write(item())

    def write(self, body):
        self.daily.write_text(f"# AI infrastructure reading brief · {DAY}\n\n" + body)

    def test_outline_matches_digest_and_is_searchable_with_its_own_citations(self):
        source = ORIGINAL.replace("/abs/", "/html/") + "#S2.SS1"
        outline = [{"heading": "Memory & routing", "body": "DWDP shards the dense weights across ranks.",
                    "source_url": source}]
        evidence_dir = self.root / "evidence"
        evidence_dir.mkdir()
        path = evidence_dir / (pages.evidence_id(ORIGINAL) + ".json")
        data = {"source_url": ORIGINAL, "outline": outline}
        path.write_text(json.dumps(data))
        block = technical_evidence.outline_markdown(outline)
        self.write(item() + "\n" + block + "\n")
        pages.build(self.root, self.output)
        index = json.loads((self.output / "index.json").read_text())
        hit, = query.search(index["items"], "DWDP routing", 3)
        self.assertEqual(query.get(index["items"], hit["id"], hit["edition"])["outline"], outline)
        for file in (DAY + "/index.html", "search/index.html"):
            self.assertIn("dwdp", (self.output / file).read_text().lower())
        self.assertIn(f'href="{source}"', (self.output / DAY / "index.html").read_text())
        home = (self.output / "index.html").read_text()
        self.assertIn(f'href="{hit["permalink"]}"', home)
        self.assertNotIn("DWDP", home)
        self.write(item() + "\n" + block.replace("shards", "replicates") + "\n")
        errors = check.public_edition_errors(self.root, pages.date.fromisoformat(DAY))
        self.assertTrue(any("outline differs" in message for message in errors))
        with self.assertRaisesRegex(ValueError, "outline differs"):
            pages.public_index(self.root)
        self.write(item())
        errors = check.public_edition_errors(self.root, pages.date.fromisoformat(DAY))
        self.assertTrue(any("missing digest outline" in message for message in errors))
        outline[0]["source_url"] = "https://example.org/unrelated"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "evidence link"):
            pages.public_index(self.root)

    def test_only_recognized_content_and_original_destinations_are_published(self):
        self.write("Unstructured private introduction\n\n" + item() +
                   "\n## Related reading\n\n[Private topic](../topics/never-publish.md)\n\n"
                   + item(title="Private material after archive boundary"))
        (self.digests / f"{DAY}.zh.md").write_text("Private translation sentinel")
        (self.root / "topics").mkdir()
        (self.root / "topics/never-publish.md").write_text("Private topic sentinel")
        self.assertEqual(pages.build(self.root, self.output), (1, 1))
        self.assertEqual(sorted(str(p.relative_to(self.output)) for p in self.output.rglob("*") if p.is_file()),
                         [f"{DAY}/index.html", "index.html", "index.json", "info/index.html", "search.js", "search/index.html", "styles.css"])
        page = (self.output / DAY / "index.html").read_text()
        self.assertIn("A safe &amp; useful result", page)
        for forbidden in ("private", "never-publish", "local model", "publisher abstract", "Related reading",
                          "Source note", "javascript", "inbox", ".zh.md", "sources/"):
            self.assertNotIn(forbidden.casefold(), page.casefold())
        parser = Links()
        parser.feed(page)
        self.assertEqual([v for _, v in parser.destinations if "://" in v], [ORIGINAL])
        for _, local in parser.destinations:
            if not local.startswith(("#", "https://")):
                target = self.output / DAY / urlsplit(local).path
                self.assertTrue(target.is_dir() or target.is_file())

    def test_structured_index_and_html_share_evidence_and_stable_permalinks(self):
        previous = "2026-12-10"
        (self.digests / (previous + ".md")).write_text(
            self.daily.read_text().replace(DAY, previous).replace(ORIGINAL, ORIGINAL.replace("v1", "v2")))
        source = ORIGINAL + "#S2"
        evidence = {"analysis": "The batching result applies to long inputs.", "analysis_url": source,
                    "tags": ["KV cache"], "formulas": [{"label": "Load condition", "expression": "t_load < t_step",
                    "context": "Both times use the same units.", "source_url": source}],
                    "metrics": [{"label": "Output throughput", "value": 2.2, "unit": "×",
                    "baseline": "Autoregressive decoding", "conditions": "GB300, concurrency one", "source_url": source}],
                    "result_tables": [{"label": "Table 2", "columns": ["Batch configuration", "P99 latency"],
                    "rows": [["Constrained < 10", "42 ms"]], "source_url": source}],
                    "figures": [{"label": "Figure 4", "description": "Output throughput at fixed concurrency.", "source_url": source}]}
        with patch.object(pages, "load_evidence", side_effect=lambda root, url, edition: evidence if url == ORIGINAL else {}):
            self.assertEqual(pages.build(self.root, self.output), (2, 2))
            machine = json.loads((self.output / "index.json").read_text())
            self.assertEqual(machine, pages.public_index(self.root))
        self.assertEqual(machine["schema_version"], 1)
        fresh, older = machine["items"]
        self.assertEqual(fresh["id"], older["id"])
        self.assertEqual(fresh["id"], pages.evidence_id(ORIGINAL))
        self.assertEqual(fresh["metrics"], evidence["metrics"])
        self.assertEqual(fresh["metric_provenance"], "source-reported")
        self.assertNotIn("metric_provenance", older)
        self.assertEqual(fresh["result_tables"], evidence["result_tables"])
        self.assertEqual(older["metrics"], [])
        self.assertEqual(older["original_url"], ORIGINAL.replace("v1", "v2"))
        self.assertEqual(len(fresh["appearances"]), 2)
        self.assertEqual(fresh["permalink"], f'{DAY}/#item-{fresh["id"]}')
        self.assertEqual(older["permalink"], f'{previous}/#item-{older["id"]}')
        page = (self.output / DAY / "index.html").read_text()
        self.assertIn('id="item-' + fresh["id"] + '"', page)
        self.assertIn("<table>", page)
        self.assertIn("<meter", page)
        self.assertIn("t_load &lt; t_step", page)
        self.assertIn("GB300, concurrency one", page)
        self.assertIn("Autoregressive decoding", page)
        self.assertIn("Figure 4", page)
        self.assertIn("Table 2 (excerpt)", page)
        self.assertIn("Constrained &lt; 10", page)
        self.assertIn("Technical analysis", page)
        self.assertNotIn("file://", json.dumps(machine))
        self.assertNotIn("private-identifier", json.dumps(machine))
        search = (self.output / "search/index.html").read_text()
        self.assertIn('href="../' + fresh["permalink"] + '"', search)
        self.assertIn("gb300, concurrency one", search)
        self.assertIn("2612.16206v1", search)
        self.assertIn("2612.16206v2", search)
        self.assertIn("t_load &lt; t_step", search)
        self.assertIn("batch configuration", search)
        self.assertIn("42 ms", search)
        self.assertNotIn("innerHTML", (self.output / "search.js").read_text())

    def test_absolute_bars_compare_only_with_their_stated_baseline(self):
        metric = {"label": "Mean TTFT", "value": 15.31, "unit": "s", "baseline": "LRU",
                  "conditions": "Agent trace", "source_url": ORIGINAL}
        self.assertEqual(pages.bar_comparisons([metric]), "")
        shown = pages.bar_comparisons([dict(metric, baseline_value=24.73)])
        self.assertIn("24.73 s", shown)
        self.assertIn("15.31 s", shown)
        self.assertIn('max="24.73" value="15.31"', shown)
        self.assertEqual(pages.bar_comparisons([dict(metric, baseline_value=-1)]), "")

    def test_evidence_links_stay_with_the_original_work_or_its_public_release_repository(self):
        self.assertTrue(pages.related_citation("https://arxiv.org/html/2612.16206v1#S2.E1", ORIGINAL))
        self.assertFalse(pages.related_citation("https://arxiv.org/html/2612.16206v2#S2.E1", ORIGINAL))
        release = "https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.7"
        self.assertTrue(pages.related_citation("https://github.com/flashinfer-ai/flashinfer/pull/9796", release))
        self.assertFalse(pages.related_citation("https://github.com/another/private-repo/pull/9796", release))
        self.assertFalse(pages.related_citation("https://unknown.example.org/research", ORIGINAL))

    def test_untrusted_or_unstructured_fields_are_omitted_without_logging_text(self):
        bad_values = ["sensitive @owner", "https://private.example/read", "name＠private.org",
                      "&lt;!-- sensitive --&gt;", "&#x68;ttps://private.corp", "[secret](../topics/a.md)",
                      "Read %68%74%74%70%73%3a%2f%2fprivate.org", "The path is /Users/user/notes.",
                      "http%253a%252f%252f127.0.0.1", "Visit private.test for details.",
                      '"><img src=x>', "Reference //hidden.example", "file:/secret", "s3://bucket/file",
                      "PRIVATE\n\nparagraph appended to the summary", "See ../inbox/link.md"]
        unscoped = item("Should not carry reader annotations") + "\nPRIVATE annotation after the source link\n"
        self.write(item() + "\n" + "\n".join(item("Unsafe", summary=v) for v in bad_values) + "\n" + unscoped)
        log = io.StringIO()
        with redirect_stderr(log):
            self.assertEqual(pages.build(self.root, self.output), (1, 1))
        self.assertIn("omitted", log.getvalue())
        self.assertNotIn("private", log.getvalue().lower())
        page = (self.output / "index.html").read_text()
        self.assertNotIn("Unsafe", page)
        self.assertNotIn("annotation", page.lower())
        self.assertEqual(pages.plain("Use torch.compile with llama.cpp."), "Use torch.compile with llama.cpp.")
        self.assertIsNone(pages.plain("Read torch.compile/private"))
        self.assertEqual(pages.plain("Restart Node.js workers."), "Restart Node.js workers.")
        self.assertIsNone(pages.plain("Read Node.js/private"))

    def test_strict_original_hosts_paths_and_wechat_share_form(self):
        good = [ORIGINAL, "https://arxiv.org/html/2612.16196v1#S2.SS3",
                "https://vllm.ai/blog/2026-12-10-zaya1.5-8b-diffusion#performance",
                "https://developer.nvidia.com/blog/communication-diagnostics/",
                "https://tech.meituan.com/2026/12/10/infra.html",
                "https://tech.meituan.com/2026/11/10/Meituan-LongCat-2.5-Open-Source.html",
                "https://github.com/sgl-project/sglang/releases/tag/v0.5.0",
                "https://mp.weixin.qq.com/s/WeChatShareId0001234567"]
        bad = ["//arxiv.org/abs/2612.16196", "http://arxiv.org/abs/2612.16196", "javascript:alert(1)",
               "https://arxiv.org.evil.com/abs/2612.16196", "https://arxiv.org@evil.test/abs/2612.16196",
               "https://vllm.ai:443/blog/example", "https://vllm.ai/blog/example?secret=123",
               "https://tech.meituan.com/2026/11/10/LongCat-2..5.html",
               "https://tech.meituan.com/2026/11/10/LongCat-2.5.html?secret=123",
               "https://vllm.ai/blog/%2e%2e/private", "https://arxiv.org/html/2612.16196#private-info",
               "https://github.com/lauthu/news/releases/tag/v1", "https://github.com/sgl-project/sglang/issues/1",
               "https://github.com/sgl-project/sglang/releases/tag/../../private",
               "https://mp.weixin.qq.com/s?__biz=secret", "https://127.0.0.1/blog/example"]
        for url in good:
            with self.subTest(url=url):
                self.assertIsNotNone(pages.original(url))
        for url in bad:
            with self.subTest(url=url):
                self.assertIsNone(pages.original(url))

    def test_symlinks_and_hardlinks_do_not_expose_other_notes(self):
        outside = self.base / "secret"
        outside.write_text(self.daily.read_text().replace(DAY, "2026-12-12").replace("safe", "private"))
        (self.digests / "2026-12-12.md").symlink_to(outside)
        os.link(outside, self.digests / "2026-12-13.md")
        with redirect_stderr(io.StringIO()):
            self.assertEqual(pages.build(self.root, self.output), (1, 1))
        self.assertNotIn("private", (self.output / "index.html").read_text())
        linked_root = self.base / "other-root"
        linked_root.mkdir()
        (linked_root / "digests").symlink_to(self.digests)
        with self.assertRaisesRegex(ValueError, "regular digests directory"):
            pages.build(linked_root, self.base / "other-site")

    def test_refuses_stale_or_redirected_output_and_checkout_writes(self):
        pages.build(self.root, self.output)
        stale = self.output / "stale-secret.txt"
        stale.write_text("keep")
        with self.assertRaisesRegex(ValueError, "must be empty"):
            pages.build(self.root, self.output)
        self.assertEqual(stale.read_text(), "keep")
        alias = self.base / "output-alias"
        alias.symlink_to(self.output, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            pages.build(self.root, alias / "new")
        with self.assertRaisesRegex(ValueError, "Use a new or empty"):
            pages.build(self.root, self.root / ".git/www")
        self.assertEqual(pages.build(self.root, self.root / ".state/pages"), (1, 1))

    def test_daily_index_and_neighbors_use_publication_days_across_gaps_and_months(self):
        for date, title, number in [("2026-11-29", "Older results", "2611.00123"),
                                    ("2026-12-13", "Recent results", "2612.17023")]:
            (self.digests / f"{date}.md").write_text(
                f"# AI infrastructure reading brief · {date}\n\n" +
                item(title=title, url=f"https://arxiv.org/abs/{number}v1"))
        pages.build(self.root, self.output)
        home = (self.output / "index.html").read_text()
        self.assertLess(home.index("Recent results"), home.index("A safe &amp; useful result"))
        self.assertLess(home.index("A safe &amp; useful result"), home.index("Older results"))
        self.assertIn('href="#month-2026-11"', home)
        self.assertIn('id="month-2026-11"', home)
        self.assertIn('href="2026-12-13/">Latest digest', home)
        self.assertEqual(home.count('class="preview"'), 3)
        dated = (self.output / DAY / "index.html").read_text()
        self.assertIn('rel="prev" href="../2026-11-29/"', dated)
        self.assertIn('rel="next" href="../2026-12-13/"', dated)
        self.assertIn(f'href="../#day-{DAY}"', dated)
        self.assertNotIn('rel="prev"', (self.output / "2026-11-29/index.html").read_text())
        self.assertNotIn('rel="next"', (self.output / "2026-12-13/index.html").read_text())

    def test_special_issue_alone_preserves_its_link_and_home_bookmarks(self):
        self.daily.unlink()
        (self.digests / pages.FIRST_FILE).write_text(
            "# AI infrastructure digest · December 11, 2026 · First edition\n\n"
            "## Example paper\n\nA short note. "
            f"[Source note]({PRIVATE_CARD}) · [Paper, section 2]({ORIGINAL})\n")
        pages.build(self.root, self.output)
        home = (self.output / "index.html").read_text()
        self.assertNotIn("Latest digest", home)
        self.assertIn(f'href="{DAY}-first/"', home)
        key = pages.evidence_id(ORIGINAL)
        self.assertIn(f'id="item-{key}"', home)
        self.assertIn(f'href="{DAY}-first/#item-{key}"', home)
        issue = (self.output / f"{DAY}-first/index.html").read_text()
        self.assertIn('href="../#special"', issue)
        self.assertNotIn('rel="next"', issue)

    def test_backfill_keeps_source_dates_and_the_daily_landing_page(self):
        key = pages.evidence_id(ORIGINAL)
        review = (f"# AI infrastructure retrospective · 2026-11-12 to {DAY}\n\n"
                  f"- [Compare the cache configurations](#item-{key})\n\n"
                  "**Scope** — Retrospective selection from the primary sources.\n\n"
                  "## Example technical finding\n\nPublished 2026-11-18\n\nA technical summary.\n\n"
                  f"Inspect the cache budget. [Source note]({PRIVATE_CARD}) · [Original source]({ORIGINAL})\n")
        (self.digests / f"{DAY}.retrospective.md").write_text(review)
        self.assertEqual(pages.build(self.root, self.output), (2, 2))
        index = pages.public_index(self.root)
        archive, = index["retrospectives"]
        self.assertEqual(archive["start_date"], "2026-11-12")
        record, = [r for r in index["items"] if r["edition"] == archive["edition"]]
        self.assertEqual(record["published_date"], "2026-11-18")
        self.assertEqual(archive["highlights"][0]["permalink"], record["permalink"])
        self.assertIn("Published 2026-11-18", (self.output / archive["edition"] / "index.html").read_text())
        home = (self.output / "index.html").read_text()
        self.assertIn("<h1>Daily Update</h1>", home)
        self.assertEqual(home.count('<section class="day"'), 1)
        self.assertIn(f'<time datetime="{DAY}">December 11, 2026</time>', home)
        self.assertIn(f'href="{archive["edition"]}/"', home)
        self.assertIn("Special issues", home)
        self.assertEqual(home.count(f'id="item-{key}"'), 1)
        self.assertIn("A technical summary.", home)
        self.assertIn(f'href="{DAY}/#item-{key}">Read the entry from this issue', home)
        self.assertNotIn("A technical summary.", (self.output / DAY / "index.html").read_text())
        self.assertIn("On this page", (self.output / DAY / "index.html").read_text())
        self.assertNotIn('rel="prev"', (self.output / DAY / "index.html").read_text())
        self.assertNotIn("Editions", home)
        self.assertIn('id="edition"', (self.output / "search/index.html").read_text())
        for invalid in (review.replace("2026-11-18", "2026-11-11"), review.replace(key, "a" * 24)):
            with self.assertRaises(ValueError):
                pages.parse_retrospective(invalid, pages.date.fromisoformat(DAY))

    def test_unsupported_format_cannot_produce_a_public_site(self):
        self.daily.write_text("# Working notes\n\nPrivate project details\n\n" + item())
        with redirect_stderr(io.StringIO()), self.assertRaisesRegex(ValueError, "No eligible"):
            pages.build(self.root, self.output)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
