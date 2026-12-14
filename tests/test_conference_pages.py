from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import build_pages as pages
from scripts import check, conferences, edition, query
from scripts.source_card import source_path


DAY = date(2026, 12, 14)
OSDI = "https://www.usenix.org/conference/osdi26/presentation/tao"
OPENREVIEW = "https://openreview.net/forum?id=9vyyfVNW1E"
HEADER = f"# AI infrastructure reading brief · {DAY}\n\n"


def paper(venue, year, url, title):
    return {"venue": venue, "year": year, "url": url, "title": title, "first_seen": str(DAY),
            "topics": ["KV cache"]}


def section(url, trailer):
    return (f"## Efficient caching\n\nPrefix reuse saves memory.\n\nLook for the hit rate. *{trailer}.* "
            f"[Source note](../sources/2026-12/entry.md) · [Original source]({url})\n")


class ConferencePagesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "archive"
        self.daily = self.root / f"digests/{DAY}.md"
        self.daily.parent.mkdir(parents=True)
        self.daily.write_text(HEADER + section("https://arxiv.org/abs/2612.16206v1", "arXiv; publisher abstract; local model"))
        self.output = self.root.parent / "site"
        self.catalog = {
            "as_of": str(DAY),
            "venues": [{"name": v, "url": conferences.VENUES[v], "scanned": 50} for v in ("OSDI", "ICLR", "NSDI")],
            "papers": [paper("OSDI", 2025, OSDI.replace("osdi26", "osdi25"), "Earlier cache study"),
                       paper("ICLR", 2026, OPENREVIEW, "Packing keys & values"),
                       paper("OSDI", 2026, OSDI, "Upcoming memory scheduling")],
        }
        path = self.root / conferences.CATALOG
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(self.catalog))

    def test_catalog_is_discoverable_but_separate_from_digest_items(self):
        self.assertEqual(pages.build(self.root, self.output), (1, 1))
        index = json.loads((self.output / "index.json").read_text())
        self.assertEqual(index["sources"]["conferences"], self.catalog)
        self.assertEqual(query.search(index["items"], "Packing", 10), [])
        self.assertNotIn("Packing", (self.output / "index.html").read_text())
        info = (self.output / "info/index.html").read_text()
        self.assertIn('href="#conferences"', info)
        self.assertIn('id="conferences"', info)
        self.assertIn('href="' + conferences.VENUES["NSDI"] + '"', info)
        self.assertIn('href="' + OPENREVIEW + '"', info)
        self.assertLess(info.index("Upcoming memory"), info.index("Earlier cache"))
        self.assertIn("Packing keys &amp; values", info)
        search = (self.output / "search/index.html").read_text()
        self.assertIn("Conference titles", search)
        self.assertIn('href="' + OPENREVIEW + '"', search)
        self.assertIn("iclr 2026", search)
        self.assertNotIn("Packing keys", search.split('<ul class="results">')[1])
        (self.root / conferences.CATALOG).unlink()
        old = pages.public_index(self.root)
        self.assertNotIn("conferences", old["sources"])
        self.assertNotIn("#conferences", pages.info_page(old))
        self.assertEqual(old["items"], index["items"])
        self.assertEqual(query.papers(old), [])

    def test_papers_cli_with_downloaded_index_and_exact_venue_filter(self):
        index = pages.public_index(self.root)
        self.assertEqual(query.papers(index, venue="osdi", limit=1), [self.catalog["papers"][2]])
        self.assertEqual(query.papers(index, "KV earlier"), [self.catalog["papers"][0]])
        self.assertEqual(query.papers(index, venue="SDI"), [])
        with self.assertRaises(ValueError):
            query.papers(index, limit=0)
        snapshot = self.root / "snapshot.json"
        snapshot.write_text(json.dumps(index))
        result = subprocess.check_output([sys.executable, query.__file__, "--index", str(snapshot),
                                          "papers", "Packing", "cache", "--venue", "iclr", "--year", "2026"])
        self.assertEqual(json.loads(result), [self.catalog["papers"][1]])

    def test_published_conference_metadata_round_trips_and_replaces_catalog_search_hit(self):
        candidate = conferences.pick({"papers": [self.catalog["papers"][2]]}, DAY, set(), set())
        card = source_path(DAY, candidate)
        edit = {"headline": "Scheduling memory", "summary": "Cache reuse avoids extra reads.",
                "mode": "editorial review", "quote": "", "why": "Compare the traces."}
        body, block = edition.make_entry(candidate, edit, "Reviewed original article", card)
        (self.root / card).parent.mkdir(parents=True)
        (self.root / card).write_text(body)
        self.daily.write_text(HEADER + block)
        self.assertEqual(check.public_archive_errors(self.root), [])
        index = pages.public_index(self.root)
        record, = index["items"]
        self.assertEqual(record["publisher"], "OSDI 2026")
        self.assertNotIn("published_date", record)
        hit, = query.search(index["items"], "OSDI 2026", 1)
        for r in (record, hit):
            self.assertEqual((r["venue"], r["venue_year"], r["source_type"]), ("OSDI", 2026, "conference"))
        self.assertIn(f'href="../{record["permalink"]}">Digest entry', pages.info_page(index))
        search = pages.search_page(index["items"], self.catalog["papers"])
        self.assertNotIn("Upcoming memory", search)
        self.assertIn("Scheduling memory", search)

    def test_venue_url_and_coverage_must_match(self):
        full = "reviewed original article; editorial review"
        for valid in (full, "publisher abstract; local model", "publisher abstract; source excerpt"):
            self.assertIsNotNone(pages.parse_edition(HEADER + section(OSDI, "OSDI 2026; " + valid), DAY))
        for tag in ("arXiv; " + full, "Reading inbox; " + full, "Unknown 2026; " + full,
                    "OSDI 2025; " + full, "NSDI 2026; " + full, "OSDI 2026; publisher abstract; editorial review",
                    "OSDI 2026; title and link only; metadata", "OSDI 2026; reviewed original article; local model"):
            with self.subTest(tag=tag):
                self.assertIsNone(pages.parse_edition(HEADER + section(OSDI, tag), DAY))
        for url in ("https://arxiv.org/abs/2612.16206v1", OSDI + "?x=1", OSDI + "#slide", OPENREVIEW):
            self.assertIsNone(pages.parse_edition(HEADER + section(url, "OSDI 2026; " + full), DAY))

    def test_openreview_paper_identity_includes_the_query(self):
        entry = pages.parse_edition(HEADER + section(OPENREVIEW, "ICLR 2026; publisher abstract; local model"), DAY)
        self.assertEqual(entry.items[0].url, OPENREVIEW)
        other = OPENREVIEW[:-1] + "z"
        self.assertNotEqual(pages.evidence_id(OPENREVIEW), pages.evidence_id(other))
        self.assertTrue(pages.related_citation(OPENREVIEW + "#abstract", OPENREVIEW))
        self.assertFalse(pages.related_citation(other + "#abstract", OPENREVIEW))
        for suffix in ("&extra=secret", "?token=abc", "#fragment"):
            self.assertIsNone(pages.original(OPENREVIEW + suffix))

    def test_conference_url_cannot_skip_venue_checks_in_other_templates(self):
        note = "[Source note](../sources/2026-12/entry.md)"
        first = ("# AI infrastructure digest · December 14, 2026 · First edition\n\n"
                 f"## Sample\n\nA finding. {note} · [Figure 1]({OSDI})\n")
        self.assertIsNone(pages.parse_edition(first, DAY, first=True))
        retrospective = ("# AI infrastructure retrospective · 2026-12-01 to 2026-12-14\n\n"
                         "**Scope** — Recent research\n\n## Sample\n\nPublished 2026-12-11\n\n"
                         f"A finding.\n\nExamine the results. {note} · [Original source]({OSDI})\n")
        with self.assertRaisesRegex(ValueError, "Invalid public source"):
            pages.parse_retrospective(retrospective, DAY)
