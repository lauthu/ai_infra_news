import io
import json
from datetime import date
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import brief, build_pages, check, collect, conferences, dblp_stream, edition, query, refresh_proceedings


DAY = date(2026, 12, 14)
URL = "https://www.usenix.org/conference/nsdi26/presentation/hei"
TITLE = "Collective Communication on GPU Clusters"
TOPIC = "Distributed training and communication"


def record(stream="nsdi", suffix="", title=TITLE):
    return {"key": f"conf/{stream}/Hei26", "year": "2026", "title": title,
            "crossref": f"conf/{stream}/2026{suffix}", "links": [URL]}


def catalog():
    return refresh_proceedings.catalog([record()], [], {}, DAY, brief.topic_patterns({"topics": {TOPIC: ["GPU clusterS"]}}))


class SourceTests(unittest.TestCase):
    def test_snapshot_across_chunks_with_entities_and_workshops(self):
        item = (b'<inproceedings mdate="2026-10-04" key="conf/nsdi/Hei26"><author>Test</author>'
                b'<title>Garc&iacute;a &amp; <i>GPU</i> Clusters.</title><year>2026</year>'
                b'<crossref>conf/nsdi/2026</crossref><ee>' + URL.encode() + b'</ee></inproceedings>')

        class Chunks(io.BytesIO):
            def read(self, size=-1):
                return super().read(19)

        docs = list(dblp_stream.records(Chunks(b"<dblp>" + item + item + b"</dblp>"), 2025))
        self.assertEqual(len(docs), 2)
        self.assertEqual(docs[0]["title"], "García & GPU Clusters.")
        self.assertNotIn("mdate", docs[0])
        self.assertEqual(list(dblp_stream.records(Chunks(item), 2027)), [])
        with self.assertRaises(ValueError):
            list(dblp_stream.records(Chunks(item[:-25]), 2025))

    def test_explicit_main_proceedings_filters(self):
        identify = refresh_proceedings.proceedings
        self.assertEqual(identify(record("supercomputer")), ("ISC High Performance", 2026))
        self.assertEqual(identify(record("asplos", "-2")), ("ASPLOS", 2026))
        self.assertIsNone(identify(record("supercomputer", "w")))
        self.assertIsNone(identify(record("sigmod", "c")))
        self.assertIsNone(identify(record("sigcomm", "pd")))
        self.assertIsNone(identify(dict(record(), crossref="conf/osdi/2026")))
        mod = dict(record(), key="journals/pacmmod/A26", volume="3")
        for number in ("4", "6"):
            self.assertEqual(identify(dict(mod, number=number)), ("SIGMOD", 2026))
        for number in ("2", "5"):
            self.assertIsNone(identify(dict(mod, number=number)))
        self.assertEqual(identify(dict(mod, key="journals/pvldb/B26", volume="20")), ("VLDB", 2027))
        pl = dict(mod, key="journals/pacmpl/C26")
        self.assertIsNone(identify(dict(pl, number="POPL")))
        self.assertEqual(identify(dict(pl, number="PLDI")), ("PLDI", 2026))

    def test_short_isc_name(self):
        paper = dict(catalog()["papers"][0], venue="ISC High Performance")
        index = {"sources": {"conferences": {"papers": [paper]}}}
        self.assertEqual(query.papers(index, venue="ISC"), [paper])
        self.assertEqual(query.papers(index, venue="SC"), [])

    def test_title_or_link_match_is_not_new_work(self):
        programs = [dict(catalog()["papers"][0], url=URL+"-alternate", title=TITLE.upper()+".")]
        patterns = brief.topic_patterns({"topics": {TOPIC: ["GPU clusters"]}})
        rows = refresh_proceedings.catalog([record(), record(title="Another paper about GPU clusters")],
                                           programs, {}, DAY, patterns)
        self.assertEqual(rows, catalog())
        item, = rows["papers"]
        self.assertIsNone(conferences.pick(rows, DAY, {}, {conferences.title_key(TITLE.lower())}))
        selected = conferences.pick(rows, DAY, {}, set())
        self.assertEqual(selected["published"], "")
        self.assertIsNone(conferences.pick(rows, DAY, {selected["id"]}, set()))
        self.assertIsNone(conferences.pick(rows, date(2026, 12, 13), {}, set()))
        item["url"] = "https://www.usenix.org.evil.invalid/conference/nsdi26/presentation/hei"
        with self.assertRaises(ValueError):
            conferences.validate(rows)


class EditionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "config").mkdir()
        (self.root / "README.md").write_text("# Test\n")
        (self.root / "config/feeds.json").write_text("[]")
        (self.root / "config/interests.json").write_text(json.dumps(
            {"topics": {TOPIC: ["GPU clusters"]}, "lookback_days": 3}))
        (self.root / conferences.CATALOG).write_text(json.dumps(catalog()))
        collect.database(self.root).close()
        git = patch("scripts.brief.archived_revisions", return_value={})
        git.start()
        self.addCleanup(git.stop)

    def test_abstract_only_and_preview_without_cached_conference_feed(self):
        body = "The schedule moves tensors between workers in two steps to reduce communication delays."
        with patch("scripts.editorial.venue_abstract.fetch", return_value=body):
            result = edition.generate(self.root, DAY, public=True)
        self.assertEqual(result["status"], "written")
        self.assertEqual(check.public_archive_errors(self.root), [])
        item, = build_pages.public_index(self.root)["items"]
        self.assertEqual((item["source_type"], item["venue"], item["venue_year"]), ("conference", "NSDI", 2026))
        replay, = edition.published_selection(self.root, DAY)["candidates"]
        self.assertEqual((replay["title"], replay["venue_year"], replay["topics"]), (TITLE, 2026, [TOPIC]))
        self.assertEqual(replay["url"], URL)

    def test_missing_abstract_does_not_archive_a_title(self):
        with patch("scripts.editorial.venue_abstract.fetch", return_value=""):
            result = edition.generate(self.root, DAY, public=True)
        self.assertEqual(result["status"], "deferred")
        self.assertFalse((self.root / "digests").exists())
        self.assertFalse((self.root / "sources").exists())

    def test_preprint_shortlist_takes_precedence(self):
        with collect.database(self.root) as db:
            stamp = "2026-12-13T20:00:00Z"
            article = collect.item("arxiv", TITLE.upper(), "https://arxiv.org/abs/2612.10001v2", "", stamp, stamp)
            collect.save(db, article, stamp)
        (self.root / "config/feeds.json").write_text('[{"id":"arxiv"}]')
        item, = brief.select(self.root, DAY, brief.timestamp("2026-12-14T04:00:00Z"))["candidates"]
        self.assertEqual(item["source"], "arxiv")
