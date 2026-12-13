from datetime import date
from email.message import Message
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import collect, notify, technical_evidence as ev


ABS = "https://arxiv.org/abs/2612.12345v2"
HTML = "https://arxiv.org/html/2612.12345v2"
DAY = date(2026, 12, 11)
PAPER = """
<section id="S1"><h2>1 Introduction</h2>
<table id="S1.E1" class="ltx_equation"><tr><td><math display="block" alttext="q=1"/></td></tr></table>
<figure id="S1.F1" class="ltx_figure"><figcaption>Figure 1: Frontmatter preview.</figcaption></figure></section>
<section id="S2"><h2>2 Scheduling algorithm</h2>
<table id="S2.E2" class="ltx_equation"><tr><td><math display="block" alttext="t=n/b"/></td></tr></table>
<table id="S2.E3" class="ltx_equation"><tr><td><math display="block" alttext="p=x+y"/></td></tr></table>
<table id="S2.E4" class="ltx_equation"><tr><td><math display="block" alttext="left"/></td>
<td><math display="block" alttext="right"/></td></tr></table>
<math display="inline" alttext="ignore"/>
<section id="S2.SS1"><h3>Other mechanism</h3></section>
<figure id="S2.F2" class="ltx_figure"><figcaption>Figure 2: Scheduler state transitions and memory.
</figcaption></figure></section>
<section id="S3"><h2>3 Evaluation</h2><figure id="S3.T1" class="ltx_table">
<figcaption>Table 1: Scheduling latency by system.</figcaption><table><tr><td>No baseline here</td></tr></table>
</figure></section>"""
ITEM = {"source": "arxiv", "url": ABS, "title": "Scheduling algorithm evaluation",
        "topics": ["Inference serving and scheduling"]}
EDITING = {"mode": "local model", "summary": "The scheduler batches related requests.",
           "why": "Grouping requests changes their waiting time.", "quote": "…the scheduler batches related requests…"}
TABLE = {"label": "Table 1", "columns": ["System", "Latency (ms)"], "rows": [["Reference", "7.2"]],
         "source_url": HTML + "#S3.T1"}


class EvidenceTests(unittest.TestCase):
    def test_canonical_identity_separates_revision_and_prefers_curated_file(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "evidence").mkdir()
            key = collect.item("arxiv", "t", ABS, "", "", "")["id"]
            for other in (ABS, HTML + "#S2.E2", "https://arxiv.org/pdf/2612.12345v3.pdf"):
                self.assertEqual(ev.evidence_id(other), key)
            previous = {"source_url": ABS.replace("v2", "v1"), "analysis": "Earlier statement."}
            current = {"source_url": ABS, "analysis": "Revised statement."}
            (root / f"evidence/{key}.json").write_text(json.dumps(previous))
            self.assertEqual(ev.load_evidence(root, ABS), {})
            with patch.object(ev, "paper_details", return_value={}):
                rel, contents = ev.supplement(root, ITEM, "Publisher abstract", EDITING)
                self.assertEqual(rel, f"evidence/{key}.v2.json")
                self.assertEqual(json.loads(contents)["analysis"], EDITING["why"])
                self.assertNotIn(EDITING["quote"], contents)
            (root / rel).write_text(json.dumps(current))
            self.assertEqual(ev.load_evidence(root, HTML + "#S2.E2"), current)
            self.assertEqual(ev.load_evidence(root, previous["source_url"]), previous)
            with patch.object(ev, "paper_details", side_effect=AssertionError):
                self.assertIsNone(ev.supplement(root, ITEM, "Publisher abstract", EDITING))

    def test_mutable_source_keeps_evidence_with_its_edition(self):
        url = "https://vllm.ai/blog/scheduler"
        key = ev.evidence_id(url)
        item = dict(ITEM, url=url, source="vllm-blog")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "evidence").mkdir()
            for slug, why in (("2026-12-10", "Read the batching results."),
                              ("2026-12-11", "Read the updated scheduling analysis.")):
                self.assertEqual(ev.load_evidence(root, url, slug), {})
                name, content = ev.supplement(root, item, "Publisher abstract", dict(EDITING, why=why), slug)
                self.assertEqual(name, f"evidence/{key}.{slug}.json")
                (root / name).write_text(content)
            self.assertEqual(ev.load_evidence(root, url, "2026-12-10")["analysis"], "Read the batching results.")
            self.assertIn("updated scheduling", ev.load_evidence(root, url, "2026-12-11")["analysis"])
            for slug in ("2026-12-09", "2026-12-11-first", None):
                self.assertEqual(ev.load_evidence(root, url, slug), {})
            self.assertIsNone(ev.supplement(root, item, "Publisher abstract", EDITING, "2026-12-11"))
            orphan = root / f"evidence/{key}.json"
            orphan.write_text(json.dumps({"source_url": url, "analysis": "Ambiguous older evidence."}))
            with self.assertRaises(ValueError):
                ev.read_file(root, orphan)
            self.assertEqual(ev.load_evidence(root, url, "2026-12-09"), {})

    def test_finite_values_required_and_no_numeric_inference(self):
        metric = dict(label="Time", value=3, unit="ms", baseline="Other", conditions="Same workload",
                      source_url=HTML + "#S3.T1")
        data = {"source_url": ABS, "metrics": [metric]}
        self.assertEqual(ev.validate(data)["metrics"][0], metric)
        for bad in (float("nan"), True, "3", float("inf")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ev.validate(dict(data, metrics=[dict(metric, value=bad)]))
        with self.assertRaises(ValueError):
            ev.validate(dict(data, metrics=[dict(metric, source_url=metric["source_url"].replace("v2", "v1"))]))
        with self.assertRaises(ValueError):
            ev.validate(dict(data, metrics=[dict(metric, baseline_value="12")]))
        self.assertEqual(ev.validate(dict(data, metrics=[dict(metric, baseline_value=12)]))["metrics"][0]["baseline_value"], 12)
        with self.assertRaises(ValueError):
            ev.validate(dict(data, analysis_url="http://127.0.0.1/"))
        with self.assertRaises(ValueError):
            ev.validate({"source_url": "https://arxiv.org", "metrics": [{"value": 1}]})

    def test_real_elements_selected_and_groups_not_split(self):
        parser = ev.PaperHTML(HTML)
        parser.feed(PAPER)
        parsed = parser.selected(ITEM["title"])
        self.assertEqual([f["expression"] for f in parsed["formulas"]], ["t=n/b", "p=x+y"])
        self.assertEqual([f["source_url"] for f in parsed["figures"]], [HTML + "#S2.F2", HTML + "#S3.T1"])
        self.assertIn("Scheduling algorithm", parsed["figures"][0]["description"])
        self.assertNotIn("Other mechanism", parsed["figures"][0]["description"])
        self.assertNotIn("metrics", parsed)

    def test_pinned_html_limits_and_deduplicates_table_links(self):
        class Response(BytesIO):
            headers = Message()

            def geturl(self):
                return HTML
        response = Response(PAPER.encode())
        response.headers["Content-Type"] = "text/html"
        with patch.object(ev, "build_opener") as opener, patch.object(ev.result_tables, "extract", return_value=[TABLE]):
            opener.return_value.open.return_value = response
            result = ev.paper_details(ABS, ITEM["title"])
            self.assertEqual(opener.return_value.open.call_args.args[0].full_url, HTML)
            self.assertEqual(result["result_tables"], [TABLE])
            self.assertEqual([f["label"] for f in result["figures"]], ["Figure 2"])
        with patch.object(ev, "build_opener", side_effect=TimeoutError):
            self.assertEqual(ev.paper_details(ABS, "Missing HTML"), {})

    def test_incomplete_equations_cannot_be_published_as_single_formulas(self):
        start = ('<section id="S2"><h2>Scheduling</h2><table class="ltx_equation" id="S2.E1">'
                 '<tr><td><math display="block" alttext="t=n"/></td>')
        for tail in ["", '<td><math display="block">+b</math></td></tr></table></section>',
                     '<td><math display="block" alttext="+b"/></td></tr></table></section>']:
            with self.subTest(tail=tail):
                self.assertNotIn("formulas", ev.paper_details(ABS, ITEM["title"], start + tail))

    def test_unread_source_and_incomplete_excerpt_do_not_generate_analysis(self):
        with TemporaryDirectory() as tmp, patch.object(ev, "paper_details", return_value={}):
            root = Path(tmp)
            self.assertIsNone(ev.supplement(root, ITEM, "Title and link only", EDITING))
            self.assertIsNone(ev.supplement(root, ITEM, "Publisher abstract",
                                            {"mode": "source excerpt", "quote": "the scheduler batches related requests…"}))

    def test_publication_accepts_new_source_evidence_and_refuses_overwrites(self):
        def staged(path, status="A"):
            old = "000000" if status == "A" else "100644"
            return f":{old} 100644 0000000 abcdef0 {status}\0{path}\0".encode()
        digest = staged(f"digests/{DAY}.md")
        key = ev.evidence_id(ABS)
        notify.check_staged(DAY, digest + staged(f"evidence/{key}.v2.json"))
        for path, status in ((f"evidence/{key}.json", "M"), ("evidence/internal.json", "A")):
            with self.subTest(path=path), self.assertRaises(ValueError):
                notify.check_staged(DAY, digest + staged(path, status))


if __name__ == "__main__":
    unittest.main()
