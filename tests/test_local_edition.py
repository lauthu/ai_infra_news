import json
import sqlite3
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path

from scripts import brief, build_pages, check, edition, local_edition, notify, technical_evidence


DAY = date(2026, 12, 14)
PAPER = "https://arxiv.org/abs/2612.10001v2"
HTML = PAPER.replace("/abs/", "/html/")
BLOG = "https://vllm.ai/blog/serving"
KEY = technical_evidence.evidence_id(PAPER)
OTHER = technical_evidence.evidence_id(BLOG)
TOPIC = "Inference serving and scheduling"


def draft(url):
    return {
        "headline": "A scheduler for mixed requests",
        "summary": "Smaller prefill chunks reduce waiting behind long prompts.",
        "analysis": "The authors measure latency only for short outputs on one GPU.",
        "analysis_url": url,
        "outline": [{"heading": "Prefill", "body": "Bound the size of each chunk.", "source_url": url}],
    }


class LocalEditionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "README.md").write_text("# Test archive\n")
        (self.root / "config").mkdir()
        (self.root / "config/feeds.json").write_text(json.dumps([{"id": "arxiv"}, {"id": "vllm-blog"}]))
        (self.root / "config/interests.json").write_text(json.dumps({"lookback_days": 2, "topics": {TOPIC: ["prefill"]}}))
        (self.root / ".state").mkdir()
        now = "2026-12-14T02:00:00Z"
        db = sqlite3.connect(self.root / ".state/news.sqlite3")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE items (id, title, url, source, published, summary, updated)")
        db.execute("CREATE TABLE feed_state (source, last_attempt, error)")
        for key, url, source in [(KEY, PAPER, "arxiv"), (OTHER, BLOG, "vllm-blog")]:
            db.execute("INSERT INTO items VALUES(?,?,?,?,?,?,?)", (key, "Prefill", url, source, now, "", now))
            db.execute("INSERT INTO feed_state VALUES(?,?,?)", (source, now, ""))
        db.commit()
        self.items = brief.select(self.root, DAY, brief.timestamp(now), accept_url=build_pages.original)["candidates"]
        self.drafts = {KEY: draft(HTML + "#S2"), OTHER: draft(BLOG)}
        self.digest = self.root / "digests" / f"{DAY}.md"
        self.topic = self.root / "topics/serving-scheduling.md"
        self.topic.parent.mkdir()
        self.topic.write_text(f"# Scheduling\n\n{edition.MARK}\n\nReader annotation.\n")

    def publish(self):
        return local_edition.publish(self.root, DAY, self.items, self.drafts)

    def test_shortlist_through_public_index_and_staging(self):
        self.drafts[KEY].update(
            tags=["scheduling"],
            metrics=[{"label": "Cache hit rate", "value": 80, "baseline_value": 60, "unit": "%",
                      "baseline": "FIFO", "conditions": "One GPU, short outputs.", "source_url": HTML + "#S3.T1"}],
            figures=[{"label": "Figure 1", "description": "Queue length by time.", "source_url": HTML + "#S3.F1"}],
            formulas=[{"label": "Hit rate", "expression": "h = hits / requests", "context": "One queue.",
                       "latex": r"h=\frac{H}{N}", "source_url": HTML + "#S2.E1"}],
        )
        result = self.publish()
        self.assertEqual(result["methods"], {"editorial review": 2})
        self.assertEqual(list(check.check(self.root)), [])
        self.assertEqual(check.public_archive_errors(self.root), [])
        records = build_pages.make_records(self.root, build_pages.read_editions(self.root))
        self.assertEqual([r["id"] for r in records], [i["id"] for i in self.items])
        paper = next(r for r in records if r["id"] == KEY)
        for field in ("analysis", "analysis_url", "summary", "metrics", "figures", "formulas", "outline", "tags"):
            self.assertEqual(paper[field], self.drafts[KEY][field])
        self.assertIn(f"evidence/{KEY}.json", result["files"])
        self.assertIn(f"evidence/{OTHER}.{DAY}.json", result["files"])
        self.assertEqual(self.topic.read_text().count("[Source note]"), 2)
        self.assertTrue(self.topic.read_text().endswith("Reader annotation.\n"))
        for card in self.root.glob("sources/*/*.md"):
            self.assertIn("Technical review by Codex", card.read_text())
        subprocess.run(["git", "add", "--", *result["files"]], cwd=self.root, check=True)
        diff = subprocess.check_output(["git", "diff", "--cached", "--raw", "-z"], cwd=self.root)
        notify.check_staged(DAY, diff)
        with self.assertRaisesRegex(ValueError, "Already published"):
            self.publish()

    def test_revision_specific_evidence_preserves_prior_version(self):
        first = self.root / f"evidence/{KEY}.json"
        first.parent.mkdir()
        old = json.dumps({"source_url": PAPER.replace("v2", "v1"), "analysis": "Earlier review."})
        first.write_text(old)
        self.assertIn(f"evidence/{KEY}.v2.json", self.publish()["files"])
        self.assertEqual(first.read_text(), old)

    def test_null_baseline_is_omitted_and_zero_is_kept(self):
        row = {"label": "Hit rate", "value": 10, "unit": "%", "baseline": "No cache",
               "conditions": "Short prompts.", "source_url": HTML}
        self.drafts[KEY]["metrics"] = [dict(row, baseline_value=None), dict(row, baseline_value=0)]
        self.publish()
        saved = technical_evidence.load_evidence(self.root, PAPER)
        self.assertNotIn("baseline_value", saved["metrics"][0])
        self.assertEqual(saved["metrics"][1]["baseline_value"], 0)
        self.assertIsNone(self.drafts[KEY]["metrics"][0]["baseline_value"])

    def test_existing_curated_evidence_blocks_entire_batch(self):
        path = self.root / f"evidence/{KEY}.json"
        path.parent.mkdir()
        content = json.dumps({"source_url": PAPER, "analysis": "My own analysis."})
        path.write_text(content)
        with self.assertRaisesRegex(ValueError, "Existing evidence"):
            self.publish()
        self.assertEqual(path.read_text(), content)
        self.assertFalse(self.digest.exists())
        self.assertFalse((self.root / "sources").exists())

    def test_incomplete_or_unpublishable_batch_leaves_no_cards(self):
        for drafts in ({KEY: draft(HTML)}, dict(self.drafts, unexpected=draft(BLOG))):
            with self.assertRaisesRegex(ValueError, "exactly one review"):
                local_edition.publish(self.root, DAY, self.items, drafts)
        self.items[1]["source"] = "unrecognized"
        with self.assertRaisesRegex(ValueError, "incomplete review"):
            self.publish()
        self.assertFalse(self.digest.exists())
        self.assertFalse((self.root / "sources").exists())
        self.assertFalse((self.root / "evidence").exists())
        self.assertNotIn("Source note", self.topic.read_text())

    def test_reject_unrelated_or_unsafe_evidence_for_review(self):
        for changes in ({"analysis_url": HTML.replace("v2", "v1")}, {"analysis_url": BLOG},
                        {"outline": []}, {"headline": "Raw @mention"}, {"summary": "Brief\n\n## Notes"},
                        {"figures": [{"label": "Figure 1", "description": "See https://example.org", "source_url": HTML}]},
                        {"source_url": BLOG}, {"tags": ["私人笔记"]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                local_edition.validate_draft({"url": PAPER}, {**self.drafts[KEY], **changes})
