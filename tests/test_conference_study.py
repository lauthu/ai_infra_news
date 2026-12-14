import json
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
