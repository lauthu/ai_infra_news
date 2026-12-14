import json
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

from scripts import brief, build_pages, check, collect, hybrid, news_reviews


TODAY = date(2026, 12, 16)
NOON = datetime(2026, 12, 16, 12, 30, tzinfo=brief.SHANGHAI)


def draft(item):
    link = item["url"].replace("/abs/", "/html/") + "#S2"
    return {
        "headline": item["title"], "changes": "Distinguishes cold starts and prefix reuse.",
        "summary": "Sharing prefix blocks reduces prefill work for repeated prompts.",
        "analysis": "The authors only tested a single worker.", "analysis_url": link,
        "outline": [{"heading": "Prefix reuse", "body": "The scheduler shares full pages.", "source_url": link}],
    }


class HybridTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "news"
        (self.root / "digests").mkdir(parents=True)
        (self.root / "sources/2026-12").mkdir(parents=True)
        (self.root / "README.md").write_text("# Test\n")
        (self.root / ".gitignore").write_text(".state/\n")
        for day, modes in [(13, ["local model"]), (14, ["local model", "editorial review", "metadata"]),
                           (15, ["source excerpt"]), (17, ["local model"])]:
            stamp = f"2026-12-{day}"
            text = f"# AI infrastructure reading brief · {stamp}\n\n"
            for n, method in enumerate(modes):
                url = f"https://arxiv.org/abs/2612.1{day}0{n}v1"
                key = build_pages.evidence_id(url)
                card = f"sources/2026-12/paper-{day}-{n}.md"
                (self.root / card).write_text(
                    f"---\nid: {key}\nurl: {url}\nupdated: {stamp}T02:00:00Z\npublished: {stamp}T02:00:00Z\n"
                    "source: arxiv\ncoverage: publisher abstract\n---\n"
                )
                text += (f"## Serving {day} paper {n}\n\nFirst summary.\n\nOriginal notes. "
                         f"*arXiv; publisher abstract; {method}.* [Source note](../{card}) · [Original source]({url})\n\n")
            (self.root / f"digests/{stamp}.md").write_text(text)

    def write(self, item, **changes):
        path = self.root / ".state/reviews" / item["edition"] / f"{item['id']}.json"
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps(dict(draft(item), **changes)))

    def test_two_missed_days_partial_retry_and_no_notification(self):
        original = {p: p.read_bytes() for p in self.root.rglob("*.md")}
        first, second, third = hybrid.queue(self.root, TODAY)
        self.assertEqual([first["edition"], second["edition"], third["edition"]],
                         ["2026-12-14", "2026-12-14", "2026-12-15"])
        self.write(first)
        self.write(second, analysis_url=second["url"].replace("v1", "v2"))
        self.write(third)
        with patch("scripts.notify.deliver", side_effect=AssertionError), patch.object(
                collect, "run", side_effect=AssertionError):
            result = hybrid.apply_reviews(self.root, TODAY)
            self.assertEqual(len(result["files"]), 2)
            self.assertEqual(len(result["rejected"]), 1)
            self.assertEqual(result["pending"], [second])
            self.write(second)
            self.assertEqual(len(hybrid.apply_reviews(self.root, TODAY)["files"]), 1)
            self.assertEqual(hybrid.apply_reviews(self.root, TODAY), {"files": [], "rejected": {}, "pending": []})
        self.assertEqual(check.public_archive_errors(self.root), [])
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*.md")}, original)
        self.assertEqual(len(list((self.root / "reviews").rglob("*.json"))), 3)

    def test_no_short_lookback_and_no_history_replacement(self):
        item = hybrid.queue(self.root, date(2027, 1, 16))[0]
        self.assertEqual(item["edition"], "2026-12-14")
        args = (self.root, item["edition"], item["id"], item["url"])
        with self.assertRaises(ValueError):
            news_reviews.save(*args, "2026-12-12", draft(item))
        news_reviews.save(*args, str(TODAY), draft(item))
        with self.assertRaises(ValueError):
            news_reviews.save(*args, str(TODAY), draft(item))
        with self.assertRaises(ValueError):
            news_reviews.review_for(*args[:3], item["url"].replace("v1", "v2"))

    def test_handoff_and_private_inputs(self):
        with patch.object(hybrid, "now", return_value=NOON.replace(hour=13, minute=50)):
            with self.assertRaisesRegex(ValueError, "window"):
                hybrid.publish(self.root, TODAY)
            self.assertEqual(hybrid.prepare(self.root, date(2026, 12, 15))["status"], "existing_digest")
        with patch.object(hybrid, "now", return_value=NOON):
            (self.root / "inbox").mkdir()
            (self.root / "inbox/personal.md").touch()
            with self.assertRaisesRegex(ValueError, "fresh public clone"):
                hybrid.prepare(self.root, TODAY)

    def test_prepared_edition_and_later_reviews_reach_a_local_bare_remote(self):
        git = hybrid.git
        remote = self.root.parent / "mirror.git"
        (self.root / "config").mkdir()
        (self.root / "config/feeds.json").write_text('[{"id":"arxiv","url":"https://arxiv.org"}]')
        (self.root / "config/interests.json").write_text('{"lookback_days": 2, "topics": {"Serving": ["cache"]}}')
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "--local", "user.name", "Test")
        git(self.root, "config", "--local", "user.email", "test@example.org")
        git(self.root, "add", ".")
        git(self.root, "commit", "-qm", "Initial editions")
        git(self.root, "init", "-q", "--bare", "-b", "main", str(remote))
        git(self.root, "remote", "add", "origin", str(remote))
        git(self.root, "push", "-q", "origin", "main")
        with self.assertRaisesRegex(ValueError, "Unexpected public repository"):
            hybrid.check_checkout(self.root)

        stamp = "2026-12-16T02:00:00Z"
        row = collect.item("arxiv", "Sharing cache pages", "https://arxiv.org/abs/2612.11600v1", "", stamp, stamp)
        with patch.object(hybrid, "ORIGIN", str(remote)), patch.object(hybrid, "now", return_value=NOON), \
                patch.object(collect, "fetch", return_value=([row], "", "")):
            hybrid.check_checkout(self.root)
            plan = hybrid.prepare(self.root, TODAY)
            item, = plan["candidates"]
            fresh = draft(item)
            del fresh["changes"]
            folder = self.root / ".state/drafts"
            folder.mkdir()
            (folder / f"{item['id']}.json").write_text(json.dumps(fresh))
            files = hybrid.publish(self.root, TODAY)["files"]
            self.assertEqual(check.public_archive_errors(self.root), [])
            commit = hybrid.push(self.root, TODAY, files, True)
            self.assertEqual(git(remote, "rev-parse", "main").decode().strip(), commit)
            self.assertEqual(hybrid.prepare(self.root, TODAY)["status"], "existing_digest")
            hybrid.check_checkout(self.root)
            pending = hybrid.queue(self.root, TODAY)
            self.assertEqual(len(pending), 3)
            for item in pending:
                self.write(item)
            reviews = hybrid.apply_reviews(self.root, TODAY)
            self.assertEqual(reviews["pending"], [])
            hybrid.push(self.root, TODAY, reviews["files"], False)
            self.assertEqual(set(git(remote, "diff", "--name-only", commit, "main").decode().splitlines()),
                             set(reviews["files"]))
            self.assertNotIn(b".state", git(remote, "ls-tree", "--name-only", "main"))
            hybrid.check_checkout(self.root)
            (self.root / "unrelated.txt").touch()
            with self.assertRaisesRegex(ValueError, "clean main checkout"):
                hybrid.check_checkout(self.root)
