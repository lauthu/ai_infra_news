import json
import unittest

from scripts import venue_sites


def volume(number):
    papers = [{"title": "Front Matter", "pdf": f"https://www.vldb.org/pvldb/vol{number}/FrontMatter.pdf"},
              {"title": "Wrong site", "pdf": f"https://example.org/pvldb/vol{number}/p1-lee.pdf"},
              {"title": "GPU   joins", "pdf": f"https://www.vldb.org/pvldb/vol{number}/p1-lee.pdf"}]
    props = {"volume": str(number), "groupedIssues": {"1": papers, "2": papers[2:]}}
    payload = json.dumps({"props": {"pageProps": props}})
    return f'<script id="__NEXT_DATA__" type="application/json">{payload}</script>'.encode()


class VenueSitesTests(unittest.TestCase):
    def test_usenix_session_heading_excludes_keynotes_controls_and_other_venues(self):
        for venue in ("OSDI", "NSDI"):
            with self.subTest(venue=venue):
                path = f"/conference/{venue.lower()}26/presentation"
                page = f"""
                <h2><a href="{path}/keynote">Keynote</a></h2>
                <h2><a href="{path}/keynote-speaker">Keynote</a></h2>
                <h2><a href="/conference/atc26/presentation/other">Other program</a></h2>
                <h2><a href="{path}/lee-yu">  Faster <em>loads</em> &amp; stores </a></h2>
                <a href="{path}/lee-yu">Available media</a>
                <a href="{path}/controls">Video</a>"""
                self.assertEqual(venue_sites.parse(venue, 2026, page.encode()), [{
                    "venue": venue, "year": 2026, "title": "Faster loads & stores",
                    "url": f"https://www.usenix.org{path}/lee-yu",
                }])

    def test_mlsys_requires_conference_abstract_from_selected_year(self):
        path = "/paper_files/paper/2026/hash/" + "f" * 32 + "-Abstract-Conference.html"
        page = "".join(f'<a title="paper title" href="{href}">GPU Scheduling</a>' for href in (
            path, path.replace("2026", "2025"), path.replace("Conference", "Workshop"),
            path.replace("Abstract", "Paper"), "https://example.com" + path))
        row, = venue_sites.parse("MLSys", 2026, page.encode())
        self.assertEqual(row["url"], "https://proceedings.mlsys.org" + path)

    def test_iclr_static_page_deduplicates_links_and_ignores_non_papers(self):
        page = b"""
            <a href="/virtual/2026/poster/123">Inference</a>
            <a href="/virtual/2026/poster/123">Duplicate</a>
            <a href="/virtual/2026/workshop/123">Workshop</a>
            <a href="/virtual/2025/poster/123">Earlier year</a>
            <a href="//example.org/virtual/2026/poster/124">External link</a>
            <a href="https://[">Malformed link</a>
            <a href="/virtual/2026/poster/125?x=1">Unexpected link</a>"""
        row, = venue_sites.parse("ICLR", 2026, page)
        self.assertEqual(row["title"], "Inference")
        self.assertEqual(row["url"], "https://iclr.cc/virtual/2026/poster/123")

    def test_sc_relative_paper_links(self):
        page = b"""
            <a href="paper_pages/pap287.html"><span class="var-sub_title">MoE training</span></a>
            <a href="paper_pages/gbv101.html"><span>Atmospheric modeling</span></a>
            <a href="poster_pages/pap100.html"><span>Different track</span></a>"""
        first, second = venue_sites.parse("SC", 2026, page)
        self.assertEqual(first["title"], "MoE training")
        prefix = "https://sc26.supercomputing.org/proceedings/papers/paper_pages/"
        self.assertEqual(first["url"], prefix + "pap287.html")
        self.assertEqual(second["url"], prefix + "gbv101.html")

    def test_vldb_volume_rollover_and_non_articles(self):
        for year, number in ((2026, 19), (2027, 20)):
            with self.subTest(year=year):
                self.assertEqual(venue_sites.sites(year)["VLDB"], f"https://www.vldb.org/pvldb/volumes/{number}/")
                row, = venue_sites.parse("VLDB", year, volume(number))
                self.assertEqual(row, {"venue": "VLDB", "year": year, "title": "GPU joins",
                                       "url": f"https://www.vldb.org/pvldb/vol{number}/p1-lee.pdf"})
        with self.assertRaises(ValueError):
            venue_sites.parse("VLDB", 2026, volume(20))

    def test_unknown_or_changed_format_is_not_a_successful_collection(self):
        for name in [*venue_sites.sites(2026), "unknown"]:
            with self.subTest(venue=name), self.assertRaises(ValueError):
                venue_sites.parse(name, 2026, b"<html><h1>Not available yet</h1></html>")
        with self.assertRaises(ValueError):
            venue_sites.parse("VLDB", 2026, b'<script id="__NEXT_DATA__">{"props": {}}</script>')
