from contextlib import redirect_stderr
from html.parser import HTMLParser
import io
import os
from pathlib import Path
import tempfile
import unittest

from scripts import build_pages as pages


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

    def test_only_recognized_content_and_original_destinations_are_published(self):
        self.write("Unstructured private introduction\n\n" + item() +
                   "\n## Related reading\n\n[Private topic](../topics/never-publish.md)\n\n"
                   + item(title="Private material after archive boundary"))
        (self.digests / f"{DAY}.zh.md").write_text("Private translation sentinel")
        (self.root / "topics").mkdir()
        (self.root / "topics/never-publish.md").write_text("Private topic sentinel")
        self.assertEqual(pages.build(self.root, self.output), (1, 1))
        self.assertEqual(sorted(str(p.relative_to(self.output)) for p in self.output.rglob("*") if p.is_file()),
                         [f"{DAY}/index.html", "index.html", "styles.css"])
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
                target = self.output / DAY / local
                self.assertTrue(target.is_dir() or target.is_file())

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

    def test_strict_original_hosts_paths_and_wechat_share_form(self):
        good = [ORIGINAL, "https://arxiv.org/html/2612.16196v1#S2.SS3",
                "https://vllm.ai/blog/2026-12-10-zaya1.5-8b-diffusion#performance",
                "https://developer.nvidia.com/blog/communication-diagnostics/",
                "https://tech.meituan.com/2026/12/10/infra.html",
                "https://github.com/sgl-project/sglang/releases/tag/v0.5.0",
                "https://mp.weixin.qq.com/s/WeChatShareId0001234567"]
        bad = ["//arxiv.org/abs/2612.16196", "http://arxiv.org/abs/2612.16196", "javascript:alert(1)",
               "https://arxiv.org.evil.com/abs/2612.16196", "https://arxiv.org@evil.test/abs/2612.16196",
               "https://vllm.ai:443/blog/example", "https://vllm.ai/blog/example?secret=123",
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

    def test_unsupported_format_cannot_produce_a_public_site(self):
        self.daily.write_text("# Working notes\n\nPrivate project details\n\n" + item())
        with redirect_stderr(io.StringIO()), self.assertRaisesRegex(ValueError, "No eligible"):
            pages.build(self.root, self.output)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
