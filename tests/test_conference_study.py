import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import build_pages, conference_study as study, query


class StudyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "repo"
        self.folder = self.root / "sources/2026-12"
        self.folder.mkdir(parents=True)
        self.stamp = "2026-12-14"
        self.cards = []
        self.rows = []
        for i, kind in enumerate(("paper", "paper", "slides", "abstract")):
            url = f"https://www.usenix.org/conference/osdi26/presentation/author-{i}"
            key = study.evidence_id(url)
            source = url if kind == "abstract" else f"https://www.usenix.org/system/files/test{i}.pdf"
            fields = dict(id=key, source="proceedings", updated=self.stamp + "T00:00:00+08:00", published="",
                          url=url, version="Public text", sha256="f" * 64, coverage=kind, venue="OSDI",
                          venue_year="2026", reviewed_on=self.stamp, model=study.MODEL, pages="1",
                          design_page="1", result_page="1", evidence_url=source, topics="KV Cache | LLM Serving")
            md = "---\n" + "".join(f"{k}: {json.dumps(v)}\n" for k, v in fields.items()) + "---\n\n"
            md += f"# Test paper {i}\n\n[OSDI 2026]({url}) · [Public text]({source})\n\n"
            for k, name in study.SECTIONS.items():
                md += f"## {name}\n\nOffloading & scheduling."
                if k in ("mechanism", "result"):
                    md += " " + study.citation(source, kind, 1)
                md += "\n\n"
            path = self.folder / f"study-{key}.md"
            path.write_text(md)
            self.cards.append(path)
            self.rows.append(study.card(path, self.stamp))
        self.config = self.root / study.MANIFEST
        self.config.parent.mkdir()
        self.manifest = dict(reviewed_on=self.stamp, count=4, scope_sha256=study.fingerprint(self.rows),
                             guides={t: dict(question="What costs dominate?", summary="Check the data path.",
                                             test="Compare hit rates.", comparisons=[dict(
                                                 focus="Movement", finding="Separate both memory tiers.",
                                                 papers=[p["id"] for p in self.rows[:2]])])
                                     for t in study.TOPICS})
        self.config.write_text(json.dumps(self.manifest))

    def test_study_is_frozen_and_separate_from_editions(self):
        index = build_pages.public_index(self.root, editions=[])
        self.assertEqual(index["items"], [])
        self.assertEqual(len(index["study"]["papers"]), 4)
        self.assertNotIn("conferences", index["sources"])
        self.assertEqual(study.counts(index["study"]["papers"])["paper"], 2)
        self.cards[1].unlink()
        with self.assertRaisesRegex(ValueError, "membership"):
            study.load(self.root)

    def test_reject_changed_title_extra_metadata_and_private_links(self):
        path = self.cards[0]
        text = path.read_text()
        for bad in (text.replace("Test paper", "Changed title"), text.replace("id: ", "extra: test\nid: "),
                    text.replace("test0.pdf", "test0.pdf?token=x"), text.replace("page=1", "page=2"),
                    text.replace("Offloading", "<script>"), text.replace("design_page: \"1\"", "design_page: \"2\"")):
            path.write_text(bad)
            with self.assertRaises(ValueError):
                study.load(self.root)

    def test_abstract_cannot_support_synthesis(self):
        self.manifest["guides"]["KV Cache"]["comparisons"][0]["papers"][0] = self.rows[3]["id"]
        self.config.write_text(json.dumps(self.manifest))
        with self.assertRaisesRegex(ValueError, "distinct papers"):
            study.load(self.root)

    def test_page_destination_and_limited_evidence(self):
        files = study.render(study.load(self.root), build_pages.document)
        self.assertIn("study/kv-cache/index.html", files)
        self.assertIn("Offloading &amp; scheduling", files[self.rows[0]["permalink"] + "index.html"])
        self.assertIn("Limited evidence", files[self.rows[3]["permalink"] + "index.html"])
        self.assertIn("test0.pdf#page=1", files[self.rows[0]["permalink"] + "index.html"])
        self.assertNotIn("#page", files[self.rows[3]["permalink"] + "index.html"])
        self.assertEqual(study.reference("deck.pptx", "slides", 2), ("Slide 2", "deck.pptx"))

    def test_overview_lists_each_paper_once_with_all_tag_filters(self):
        snapshot = study.load(self.root)
        snapshot["papers"][0].update(title="Transfer & scheduling", venue="USENIX ATC", venue_year=2025)
        page = study.overview(snapshot)
        self.assertIn('<option value="kv-cache">KV Cache</option>', page)
        self.assertEqual(page.count('<option value="OSDI">'), 1)
        self.assertIn('<option value="USENIX ATC">USENIX ATC</option>', page)
        self.assertLess(page.index('<option value="2026">'), page.index('<option value="2025">'))
        self.assertEqual(page.count('data-topics="kv-cache llm-serving"'), 4)
        self.assertIn('data-conference="USENIX ATC" data-year="2025"', page)
        self.assertEqual(page.count('data-coverage="paper"'), 2)
        self.assertEqual(page.count('data-coverage="slides"'), 1)
        self.assertEqual(page.count('data-coverage="abstract"'), 1)
        self.assertIn('Transfer &amp; scheduling', page)
        for item in [*snapshot["papers"], *snapshot["guides"].values()]:
            self.assertEqual(page.count(f'href="../{item["permalink"]}"'), 1)

    def test_filter_script_is_scoped_to_overview(self):
        pages = study.render(study.load(self.root), build_pages.document)
        self.assertEqual([path for path, html in pages.items() if 'src="../study.js"' in html],
                         ["study/index.html"])
        self.assertIn('href="../?topic=kv-cache"', pages["study/kv-cache/index.html"])
        overview = pages["study/index.html"]
        for key in ("topic", "conference", "year", "coverage", "q"):
            self.assertIn(f'<label for="{key}">', overview)
            self.assertIn(f'id="{key}"', overview)
        self.assertIn('id="study-count" role="status"', overview)
        self.assertIn('id="study-empty" hidden', overview)
        self.assertIn('id="clear-filters"', overview)

    def test_archived_study_link_and_default_search_visibility(self):
        snapshot = study.load(self.root)
        current = {p["id"]: p for p in snapshot["papers"]}
        old, kept = snapshot["papers"][:2]
        current[old["id"]] = dict(old, permalink="2026-12-15/#item-" + old["id"])
        pages = study.render(snapshot, build_pages.document, current)
        self.assertIn(f'href="../../2026-12-15/#item-{old["id"]}"', pages[old["permalink"] + "index.html"])
        self.assertNotIn("Archived study note", pages[kept["permalink"] + "index.html"])
        results = study.search_results(snapshot, lambda p: [p["title"]], current)
        self.assertEqual(results.count(' data-archived hidden'), 1)
        self.assertIn(f'data-archived hidden><a href="../{old["permalink"]}"', results)
        self.assertIn('aria-live="polite">3</span>', results)

    def test_five_site_links_resolve_from_home_digest_and_nested_study_pages(self):
        day = "2026-12-13"
        (self.root / "digests").mkdir()
        (self.root / "digests" / f"{day}.md").write_text(
            f"# AI infrastructure reading brief · {day}\n\n## Cache sharing\n\nA summary.\n\n"
            "Read the evidence. *arXiv; publisher abstract; local model.* "
            "[Source note](../sources/2026-12/example.md) · [Original source](https://arxiv.org/abs/2612.16206v1)\n")
        output = self.root.parent / "site"
        build_pages.build(self.root, output)
        labels = ["Daily Update", "Search", "Conference Study", "Info", "JSON Index"]
        destinations = [output, output / "search", output / "study", output / "info", output / "index.json"]
        for page in output.rglob("*.html"):
            with self.subTest(path=page.relative_to(output)):
                nav = page.read_text().split('<nav aria-label="Site">', 1)[1].split("</nav>", 1)[0]
                links = re.findall(r'<a href="([^"]+)"([^>]*)>([^<]+)</a>', nav)
                self.assertEqual([label for _, _, label in links], labels)
                self.assertEqual([(page.parent / url).resolve() for url, _, _ in links], destinations)
                section = page.relative_to(output).parts[0]
                active = {"search": "Search", "study": "Conference Study", "info": "Info"}.get(section, "Daily Update")
                self.assertEqual([name for _, attrs, name in links if 'aria-current="page"' in attrs], [active])

    def test_search_filter_and_exact_get(self):
        snap = self.root / "index.json"
        snap.write_text(json.dumps(build_pages.public_index(self.root, editions=[])))

        def lookup(*args):
            return json.loads(subprocess.check_output([sys.executable, query.__file__, "--index", str(snap), *args]))

        hits = lookup("study", "scheduling", "--topic", "llm serving", "--venue", "osdi", "--coverage", "paper")
        self.assertEqual(len(hits), 2)
        self.assertEqual(lookup("search", "offloading")[0]["source_type"], "study")
        row = lookup("get", hits[0]["id"], "--edition", hits[0]["edition"])
        self.assertEqual(row["coverage"], "paper")
        self.assertIn("scheduling", row["mechanism"])
