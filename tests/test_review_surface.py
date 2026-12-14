import json
from pathlib import Path
import tempfile
import unittest

from scripts import build_pages as pages
from scripts import check, news_reviews, query


DAY, REVIEWED = "2026-12-12", "2026-12-14"
URL = "https://arxiv.org/abs/2612.16206v1"
KEY = pages.evidence_id(URL)
TITLE = "Cache sharing on a single GPU"
SOURCE = URL.replace("/abs/", "/html/") + "#S3"
ORIGINAL = "Batching accelerates prefill."


def draft():
    return {
        "headline": TITLE,
        "changes": "Separates the warm-cache comparison from the original estimate.",
        "summary": "Prefix reuse cuts prefill time when requests share a long prompt.",
        "analysis": "A cold cache cannot skip prompt computation. The comparison uses a warm cache.",
        "analysis_url": SOURCE,
        "tags": ["KV cache", "Prompt reuse"],
        "outline": [{"heading": "Deduplication", "body": "The scheduler shares complete pages across requests.",
                     "source_url": SOURCE}],
        "metrics": [{"label": "Median prefill latency", "value": 11.75, "unit": "ms", "baseline_value": 20,
                     "baseline": "No reuse", "conditions": "One GPU, warm cache, repeated input.",
                     "source_url": SOURCE}],
        "figures": [{"label": "Figure 1", "description": "Prefill time by prefix length.", "source_url": SOURCE}],
        "formulas": [],
    }


class ReviewSurfaceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "checkout"
        self.output = self.root.parent / "public"
        card = self.root / "sources/2026-12/item.md"
        card.parent.mkdir(parents=True)
        card.write_text(f"---\nid: {KEY}\nurl: {URL}\n---\n")
        self.digest = self.root / "digests" / f"{DAY}.md"
        self.digest.parent.mkdir()
        self.digest.write_text(
            f"# AI infrastructure reading brief · {DAY}\n\n## {TITLE}\n\n{ORIGINAL}\n\n"
            "Keep this annotation. *arXiv; publisher abstract; local model.* "
            f"[Source note](../sources/2026-12/item.md) · [Original source]({URL})\n"
        )
        self.original, = pages.public_index(self.root)["items"]
        self.path = self.root / "reviews" / DAY / f"{KEY}.json"

    def test_review_leads_without_rewriting_the_digest_or_original_index_fields(self):
        before = self.digest.read_bytes()
        news_reviews.save(self.root, DAY, KEY, URL, REVIEWED, draft())
        self.assertEqual(check.public_archive_errors(self.root), [])
        self.assertEqual(pages.build(self.root, self.output), (1, 1))
        self.assertEqual(before, self.digest.read_bytes())
        items = json.loads((self.output / "index.json").read_text())["items"]
        entry = query.get(items, KEY, DAY)
        self.assertEqual({k: v for k, v in entry.items() if k != "review"}, self.original)
        self.assertEqual(entry["review"]["summary"], draft()["summary"])
        self.assertEqual(entry["review"]["metric_provenance"], "source-reported")
        home = (self.output / "index.html").read_text()
        self.assertIn(draft()["summary"], home)
        self.assertIn(f'href="{entry["permalink"]}"', home)
        self.assertNotIn(ORIGINAL, home)
        page = (self.output / DAY / "index.html").read_text()
        visible, archived = page.split('<details class="original">')
        for value in (URL, SOURCE, REVIEWED, draft()["summary"], draft()["changes"],
                      "Deduplication", "11.75 ms", "Figure 1"):
            self.assertIn(value, visible)
        self.assertNotIn(ORIGINAL, visible)
        self.assertIn(ORIGINAL, archived)
        self.assertIn("Keep this annotation.", archived)
        search = (self.output / "search/index.html").read_text()
        self.assertIn("deduplication", search)
        self.assertIn("Reviewed " + REVIEWED, search)
        self.assertIn("<p>" + draft()["summary"] + "</p>", search)
        self.assertNotIn("<p>" + ORIGINAL + "</p>", search)
        self.assertEqual(query.search(items, "batching", 5), [])
        self.assertEqual(query.search(items, "batching", 5, history=True)[0]["id"], KEY)
        for term in ("deduplication 11.75", "warm-cache", REVIEWED):
            hit, = query.search(items, term, 5)
            self.assertEqual(hit["reviewed_on"], REVIEWED)
            self.assertEqual(hit["summary"], draft()["summary"])
            self.assertEqual(hit["tags"], draft()["tags"])

    def test_revised_evidence_outranks_a_match_only_in_the_old_text(self):
        old = {**self.original, "review": {**draft(), "reviewed_on": REVIEWED}}
        current = {**old, "id": "second", "summary": "Reuse cuts prefill time.",
                   "review": {**old["review"], "summary": ORIGINAL}}
        self.assertEqual([h["id"] for h in query.search([old, current], "batching", 2)], ["second"])
        hits = query.search([old, current], "batching", 2, history=True)
        self.assertEqual([hit["id"] for hit in hits], ["second", KEY])

    def test_missing_review_metrics_never_reuse_draft_measurements(self):
        item = {**self.original, "review": {"reviewed_on": REVIEWED, "summary": "Corrected."},
                "metrics": [{"value": 99.77}], "metric_provenance": "source-reported"}
        hit = query.get([item], KEY)
        self.assertNotIn("metrics", hit)
        self.assertNotIn("metric_provenance", hit)
        self.assertEqual(query.search([item], "99.77", 1), [])
        self.assertEqual(query.get([item], KEY, DAY)["metrics"], item["metrics"])

    def test_public_projection_protects_editorial_entries(self):
        self.assertNotIn("method", self.original)
        news_reviews.save(self.root, DAY, KEY, URL, REVIEWED, draft())
        self.digest.write_text(self.digest.read_text().replace("local model", "editorial review"))
        self.assertEqual(pages.read_editions(self.root)[0].items[0].method, "editorial review")
        with self.assertRaises(ValueError):
            pages.public_index(self.root)

    def test_review_stays_with_its_edition_and_revision(self):
        news_reviews.save(self.root, DAY, KEY, URL, REVIEWED, draft())
        next_day = "2026-12-13"
        newer = self.digest.with_name(f"{next_day}.md")
        newer.write_text(self.digest.read_text().replace(DAY, next_day).replace("v1", "v2"))
        index = pages.public_index(self.root)
        items = index["items"]
        pointer = index["current"][KEY]
        self.assertEqual(pointer["edition"], DAY)
        self.assertTrue(pointer["reviewed"])
        self.assertEqual(pointer["reading"], "review")
        current = query.get(items, KEY)
        self.assertEqual(current["original_url"], URL)
        self.assertEqual(current["summary"], draft()["summary"])
        self.assertNotIn("editorial_context", current)
        self.assertNotIn("review", current)
        self.assertEqual(query.get(items, KEY, next_day)["original_url"], URL.replace("v1", "v2"))
        pages.build(self.root, self.output)
        home = (self.output / "index.html").read_text()
        self.assertIn(draft()["summary"], home)
        self.assertIn("Version history", home)
        self.assertEqual(home.count(f'id="item-{KEY}"'), 1)
        self.assertEqual(home.count(draft()["summary"]), 1)
        self.assertIn(f'href="{DAY}/#item-{KEY}"', home)
        self.assertIn(f'href="{next_day}/#item-{KEY}"', home)
        self.assertIn("Current reading", (self.output / next_day / "index.html").read_text())
        search = (self.output / "search/index.html").read_text()
        self.assertIn('data-edition="2026-12-13" data-archived hidden', search)
        self.assertIn('data-archive=', search)
        hit, = query.search(items, "deduplication", 5)
        self.assertEqual(hit["edition"], DAY)
        self.assertEqual(query.get(items, KEY, DAY)["review"]["analysis_url"], SOURCE)

    def test_unmatched_and_cross_revision_reviews_are_rejected(self):
        news_reviews.save(self.root, DAY, KEY, URL, REVIEWED, draft())
        data = json.loads(self.path.read_text())
        data["metrics"][0]["source_url"] = SOURCE.replace("v1", "v2")
        self.path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            pages.public_index(self.root)
        self.path.rename(self.path.with_name("missing.json"))
        self.assertTrue(any("no matching daily edition" in msg for msg in check.public_archive_errors(self.root)))


if __name__ == "__main__":
    unittest.main()
