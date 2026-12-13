import json
import sqlite3
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path

from scripts import brief


class BriefTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "config").mkdir()
        (self.root / "config/interests.json").write_text(json.dumps({
            "lookback_days": 3, "topics": {"推理": ["vLLM", "推理服务"]}
        }), encoding="utf-8")
        (self.root / ".state").mkdir()
        self.db = sqlite3.connect(self.root / ".state/news.sqlite3")
        self.addCleanup(self.db.close)
        self.db.execute("""CREATE TABLE items (
            id TEXT PRIMARY KEY, title, url, source, published, summary, updated, first_seen, in_inbox, inbox_seen
        )""")
        self.today = date(2026, 12, 11)
        self.now = brief.timestamp("2026-12-11T06:00:00Z")

    def item(self, key, title="vLLM", source="arxiv", url=None,
             published="2026-12-10T23:00:00Z", updated="2026-12-10T23:00:00Z",
             first_seen="2026-12-11T04:00:00Z", inbox_seen=""):
        self.db.execute("INSERT INTO items VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (key, title, url or "https://example.com/" + key, source,
                         published, "", updated, first_seen, int(source == "inbox" or bool(inbox_seen)), inbox_seen))
        self.db.commit()

    def select(self):
        return brief.select(self.root, self.today, self.now)

    def commit_card(self, filename, content):
        (self.root / "sources").mkdir(exist_ok=True)
        path = self.root / "sources" / filename
        path.write_text(content, encoding="utf-8")
        subprocess.run(["git", "-C", str(self.root), "add", "sources"], check=True)
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=Test",
                        "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                        "commit", "-qm", "source note"], check=True)
        return path

    def test_windows_interest_diversity_and_url_dedup(self):
        self.item("a", title="中文推理服务", url="https://example.com/same?utm_source=email")
        self.item("b", title="中文推理服务", source="other", url="https://example.com/same")
        self.item("c")
        self.item("d")
        self.item("e", source="engineering")
        self.item("f", source="science")
        self.item("g", source="hardware")
        self.item("unrelated", title="vllmware")
        self.item("future", source="other", updated="2026-12-11T06:00:01Z")
        self.item("stale", source="other", published="2026-12-08T15:59:59Z",
                  updated="2026-12-08T15:59:59Z")
        self.item("inbox", title="手工链接", source="inbox", published="", updated="")
        items = self.select()["candidates"]
        ids = [i["id"] for i in items]
        self.assertEqual(len(items), 5)
        self.assertIn("inbox", ids)
        self.assertEqual(len({"a", "b"}.intersection(ids)), 1)
        self.assertLessEqual(sum(i["source"] == "arxiv" for i in items), 2)
        self.assertFalse({"future", "stale", "unrelated"}.intersection(ids))

    def test_committed_card_wins_over_draft_and_inbox_cache_rebuild(self):
        self.item("a")
        path = self.commit_card("a.md", '---\nid: "a"\nupdated: "2026-12-10T23:00:00+00:00"\n---\n# A')
        self.item("b", source="inbox")
        self.commit_card("b.md", "---\nid: b\nupdated: 2026-01-01T00:00:00Z\n---\n# B")
        path.write_text("---\nid: a\nupdated: 2025-01-01T00:00:00Z\n---\n", encoding="utf-8")
        self.assertEqual(self.select()["status"], "no_candidates")
        self.db.execute("UPDATE items SET updated='2026-12-11T05:01:02Z' WHERE id='a'")
        self.db.commit()
        self.assertEqual([i["id"] for i in self.select()["candidates"]], ["a"])

    def test_existing_digest_wins_even_without_database(self):
        (self.root / "digests").mkdir()
        (self.root / "digests/2026-12-11.md").write_text("# 已写日报\n", encoding="utf-8")
        (self.root / ".state/news.sqlite3").unlink()
        self.assertEqual(self.select(), {"date": "2026-12-11", "status": "existing_digest",
                                        "digest": "digests/2026-12-11.md", "candidates": []})

    def test_arxiv_versions_survive_cache_rebuild_and_shared_announcement_dates(self):
        base = "https://arxiv.org/abs/2612.16457"
        posted = "2026-12-10T09:53:55Z"
        announced = "2026-12-11T05:00:00Z"
        self.commit_card("paper.md", f'---\nid: paper\nupdated: {posted}\nurl: "{base}v9"\n---\n')
        self.item("paper", url=base + "v9", updated=announced)
        # RSS timestamps can be later than the API timestamp for the same paper.
        self.assertEqual(self.select()["status"], "no_candidates")
        self.db.execute("UPDATE items SET url=?,updated=? WHERE id='paper'", (base + "v10", posted))
        self.db.commit()
        row, = self.select()["candidates"]
        self.assertEqual(row["previous_card"], "sources/paper.md")
        self.assertEqual(row["updated"], posted)
        self.commit_card("revision.md", f"---\nid: paper\nupdated: {posted}\nurl: {base}v10\n---\n")
        self.db.execute("UPDATE items SET url=?,updated=? WHERE id='paper'", (base + "v9", announced))
        self.db.commit()
        self.assertEqual(self.select()["status"], "no_candidates")
        stale = "2026-12-01T05:00:00Z"
        self.db.execute("UPDATE items SET url=?,published=?,updated=? WHERE id='paper'", (base + "v11", stale, stale))
        self.db.commit()
        self.assertEqual(self.select()["status"], "no_candidates")

    def test_new_manually_shared_arxiv_version_links_the_latest_committed_version(self):
        base = "https://arxiv.org/abs/2611.32545"
        for revision in ("v3", "v2"):
            self.commit_card(revision + ".md", f"---\nid: paper\nupdated: 2026-12-10T00:00:00Z\nurl: {base}{revision}\n---\n")
        self.item("paper", url=base + "v4", source="inbox")
        row, = self.select()["candidates"]
        self.assertEqual(row["previous_card"], "sources/v3.md")

    def test_removed_subscriptions_cannot_reappear_from_cache(self):
        (self.root / "config/feeds.json").write_text(json.dumps([{"id": "arxiv"}]))
        self.item("a", source="wechat-retired")
        self.item("b", source="arxiv")
        self.item("c", source="inbox")
        self.item("d", source="retired-blog", inbox_seen="2026-12-11T05:00:00Z")
        self.assertEqual({i["id"]: i["source"] for i in self.select()["candidates"]},
                         {"b": "arxiv", "c": "inbox", "d": "inbox"})

    def test_unsupported_shared_links_do_not_spend_the_inbox_quota(self):
        for key in ("a", "b", "c"):
            self.item(key, source="inbox")
        selection = brief.select(self.root, self.today, self.now, accept_url=lambda url: url.endswith("/c"))
        self.assertEqual(selection["deferred_public"], ["a", "b"])
        self.assertEqual([row["id"] for row in selection["candidates"]], ["c"])

    def test_release_description_edits_do_not_repeat_a_tag(self):
        base = "https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.8rc"
        self.commit_card("old.md", f"---\nid: old\nurl: {base}3\nupdated: 2026-12-10T01:00:00Z\n---\n")
        self.item("old", source="flashinfer-releases", url=base + "3")
        self.item("new", source="flashinfer-releases", url=base + "4")
        self.assertEqual([row["id"] for row in self.select()["candidates"]], ["new"])

    def test_wechat_preview_replays_only_configured_relevant_revisions(self):
        (self.root / "digests").mkdir()
        (self.root / "digests/2026-12-11.md").write_text("# Published")
        (self.root / "config/feeds.json").write_text(json.dumps([
            {"id": "wechat-one", "type": "wechat"}, {"id": "blog"}]))
        for name in ("a", "b", "c"):
            self.item(name, source="wechat-one")
        self.item("off-topic", title="Music", source="wechat-one")
        self.item("stale", source="wechat-one", published="2026-11-01T00:00:00Z", updated="2026-11-01T00:00:00Z")
        self.item("not-configured", source="wechat-retired")
        self.item("blog", source="blog")
        self.commit_card("a.md", "---\nid: a\nupdated: 2026-12-10T23:00:00Z\n---\n")
        replay = brief.select(self.root, self.today, self.now, wechat_preview=True)
        self.assertEqual([x["id"] for x in replay["candidates"]], ["a", "b"])
        self.assertEqual(self.select()["status"], "existing_digest")

    def test_today_hand_share_can_surface_old_feed_item_once(self):
        old = "2026-11-10T06:00:00Z"
        shared = "2026-12-11T05:00:00Z"
        self.item("archive", title="通信备忘", published=old, updated=old, first_seen=old, inbox_seen=shared)
        self.item("later", published=old, updated=old, first_seen=old, inbox_seen="2026-12-12T04:00:00Z")
        row, = self.select()["candidates"]
        self.assertEqual((row["id"], row["source"], row["published"], row["updated"], row["inbox_seen"]),
                         ("archive", "arxiv", old, old, shared))
        self.assertEqual(row["topics"], ["Manual inbox"])
        self.commit_card("old.md", f"---\nid: archive\nupdated: {old}\n---\n")
        self.assertEqual(self.select()["status"], "no_candidates")


if __name__ == "__main__":
    unittest.main()
