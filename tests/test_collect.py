from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import collect


class CollectorTests(unittest.TestCase):
    def test_arxiv_url_variants_share_identity_and_revision(self):
        canonical = "https://arxiv.org/abs/2612.16206v1"
        for path in ("abs/2612.16206v1/", "html/2612.16206v1/", "pdf/2612.16206V1.pdf"):
            self.assertEqual(collect.urls("https://arxiv.org/" + path), collect.urls(canonical))

    def test_rss_arxiv_revision_and_inbox_duplicates(self):
        rss = b"""<rss><channel><item><title>KV cache</title>
        <link>https://arxiv.org/abs/2601.00099</link>
        <guid>oai:arXiv.org:2601.00099v2</guid><description>Abstract text</description>
        <pubDate>Tue, 15 Sep 2026 00:00:00 -0400</pubDate></item></channel></rss>"""
        v2, = collect.parse_feed(rss, "arxiv", "https://rss.arxiv.org/")
        v3, = collect.parse_feed(rss.replace(b"v2", b"v3"), "arxiv", "https://rss.arxiv.org/")
        self.assertEqual(v2["url"], "https://arxiv.org/abs/2601.00099v2")
        self.assertEqual(v2["published"], "2026-09-15T04:00:00Z")
        with TemporaryDirectory() as tmp:
            db = collect.database(Path(tmp))
            self.addCleanup(db.close)
            manual = collect.item("inbox", "manual", "https://arxiv.org/pdf/2601.00099v2.pdf", "", "", "")
            collect.save(db, manual, "2026-09-15T07:00:00Z")
            collect.save(db, v2, "2026-09-15T07:00:01Z")
            collect.save(db, v3, "2026-09-16T07:00:00Z")
            collect.save(db, v2, "2026-09-17T07:00:00Z")
            rows = db.execute("SELECT * FROM items").fetchall()
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual((row["source"], row["in_inbox"], row["revision"]), ("arxiv", 1, "v3"))
            # The same announcement timestamp can cover two different revisions.
            self.assertEqual(row["updated"], "2026-09-15T04:00:00Z")

    def test_old_feed_item_retains_first_manual_submission_across_reruns(self):
        url = "https://example.org/releases/v1"
        with TemporaryDirectory() as tmp:
            db = collect.database(Path(tmp))
            self.addCleanup(db.close)
            feed = collect.item("project", "Release v1", url, "", "2026-03-01T12:00:00Z", "")
            manual = collect.item("inbox", "An old release", url, "", "", "")
            collect.save(db, feed, "2026-03-02T12:00:00Z")
            collect.save(db, manual, "2026-12-11T06:00:00Z")
            collect.save(db, feed, "2026-12-12T06:00:00Z")
            collect.save(db, manual, "2026-12-13T06:00:00Z")
            result = db.execute("SELECT updated,first_seen,inbox_seen,source FROM items").fetchone()
            self.assertEqual(tuple(result), ("2026-03-01T12:00:00Z", "2026-03-02T12:00:00Z",
                                            "2026-12-11T06:00:00Z", "project"))

    def test_newer_inbox_revision_wins_over_stale_feed_in_either_order(self):
        base = "https://arxiv.org/abs/2611.32545"
        seen = "2026-12-11T06:00:00Z"
        for order in (("arxiv", "inbox"), ("inbox", "arxiv")):
            with self.subTest(order=order), TemporaryDirectory() as tmp:
                db = collect.database(Path(tmp))
                self.addCleanup(db.close)
                entries = {
                    "arxiv": collect.item("arxiv", "Old", base + "v2", "Old summary", "2026-12-01T06:00:00Z", ""),
                    "inbox": collect.item("inbox", "New", base + "v3", "", "", ""),
                }
                for source in order:
                    collect.save(db, entries[source], seen)
                row = db.execute("SELECT source,url,title,summary,updated FROM items").fetchone()
                self.assertEqual(tuple(row), ("inbox", base + "v3", "New", "", seen))
                current = collect.item("arxiv", "New paper", base + "v3", "Current summary", seen, "")
                collect.save(db, current, seen)
                row = db.execute("SELECT source,url,summary FROM items").fetchone()
                self.assertEqual(tuple(row), ("arxiv", base + "v3", "Current summary"))

    def test_concurrent_old_database_migration(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".state").mkdir()
            legacy = sqlite3.connect(root / ".state/news.sqlite3")
            legacy.executescript("""
                CREATE TABLE items (id TEXT PRIMARY KEY, source TEXT, first_seen TEXT, in_inbox INTEGER);
                INSERT INTO items VALUES ('a', 'inbox', '2026-06-09T00:00:00Z', 1);
                INSERT INTO items VALUES ('b', 'project', '2026-06-08T00:00:00Z', 1);
            """)
            legacy.close()

            def migrate():
                db = collect.database(root)
                try:
                    return [r[0] for r in db.execute("SELECT inbox_seen FROM items ORDER BY id")]
                finally:
                    db.close()
            with ThreadPoolExecutor(max_workers=2) as executor:
                futures = [executor.submit(migrate) for _ in range(2)]
                for result in futures:
                    self.assertEqual(result.result(), ["2026-06-09T00:00:00Z", ""])

    def test_partial_failure_and_hand_submitted_links(self):
        atom = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>GPU notes</title>
        <link href="/a?utm_source=feed"/><updated>2026-09-15T07:00:00Z</updated>
        <content type="html">&lt;p&gt;An overview.&lt;/p&gt;</content></entry></feed>"""
        def fake_fetch(feed, cached):
            if feed["id"] == "failed":
                raise TimeoutError("timeout")
            return collect.parse_feed(atom, feed["id"], feed["url"]), "etag1", None

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            (root / "config/feeds.json").write_text(json.dumps([
                {"id": "good", "url": "https://example.org/feed"},
                {"id": "failed", "url": "https://example.net/feed"}]))
            inbox = root / "inbox"
            inbox.mkdir()
            (inbox / "README.md").write_text("[example](https://example.org/ignore)")
            (inbox / "links.md").write_text(
                "- [One](https://example.org/a)\n- [文章](https://mp.weixin.qq.com/s/test?scene=1&pass_ticket=abc)\n"
                "https://mp.weixin.qq.com/s/test")
            with patch.object(collect, "fetch", fake_fetch):
                for _ in range(2):
                    self.assertEqual(collect.run(root, date(2026, 9, 15)), 0)
            with sqlite3.connect(root / ".state/news.sqlite3") as db:
                rows = db.execute("SELECT url,source,summary,in_inbox,first_seen,updated FROM items ORDER BY source").fetchall()
                self.assertEqual(len(rows), 2)
                self.assertEqual(rows[0][:4], ("https://example.org/a", "good", "An overview.", 1))
                self.assertEqual(rows[1][:2], ("https://mp.weixin.qq.com/s/test", "inbox"))
                self.assertEqual(rows[1][4], rows[1][5])
                self.assertEqual(db.execute("SELECT error FROM feed_state WHERE source='failed'").fetchone()[0], "timeout")


if __name__ == "__main__":
    unittest.main()
