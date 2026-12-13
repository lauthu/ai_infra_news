import io
import json
from datetime import date
from email.message import Message
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import build_pages, edition, editorial, reading_outline, technical_evidence


URL = "https://vllm.ai/blog/cache-allocator"
ITEM = {"url": URL, "source": "vllm-blog", "id": technical_evidence.evidence_id(URL),
        "title": "Cache allocation for batched inference", "summary": "A feed headline",
        "updated": "2026-12-12T03:00:00Z", "published": "2026-12-12T03:00:00Z", "topics": []}
DAY = date(2026, 12, 12)
HTML = """<main><article><h1>Cache allocation</h1><p>{intro}</p>
<h2 id="placement">Memory placement</h2><p>The engine moves inactive cache blocks to host memory when a request is paused.</p>
<h2 id="packing">Packing work</h2><p>The scheduler groups requests by tensor length to limit the number of padding tokens.</p>
<h2 id="installation">Getting started</h2><p>Run the following commands to install and run the packaged project.</p>
<h2 id="math">Equivalent in the exact model at <math><mi>n</mi></math>.</h2>
<p>The paper provides a proof involving the relative sizes of the two graphs.</p>
<h2>References</h2><p>These references include additional background on the GPU experiments.</p>
</article><aside><article><h2>Unrelated item</h2><p>A different publisher talks about the scheduler and caching.</p>
</article></aside></main>""".format(intro="The public overview discusses a different stage. " * 60)


class Response(io.BytesIO):
    def __init__(self, text):
        super().__init__(text.encode())
        self.headers = Message()
        self.headers["Content-type"] = "text/html"


def mock_note(endpoint, instruction, context):
    if "inactive cache" in context:
        return "Paused requests keep their cache blocks in host memory."
    if "tensor length" in context:
        return "Length-aware request groups reduce the padding needed for a batch."
    raise AssertionError(context)


class ReadingOutlineTests(unittest.TestCase):
    def test_real_entrypoint_uses_late_sections_and_publishes_same_evidence(self):
        with TemporaryDirectory() as work, TemporaryDirectory() as preview:
            root = Path(work)
            report = {"status": "ready", "digest": f"digests/{DAY}.md", "candidates": [ITEM]}
            opener = patch.object(editorial, "build_opener")
            with opener as get, patch.object(edition.brief, "select", return_value=report), \
                 patch.object(edition, "show_feed_coverage", return_value=""), \
                 patch.object(editorial, "reading_sentence", side_effect=mock_note), \
                 patch.object(editorial, "reading_fields", return_value={"first": "storing paused requests’ cache blocks in host memory",
                                                                          "second": "grouping a batch to reduce padding"}):
                get.return_value.open.side_effect = lambda *a, **kw: Response(HTML)
                result = edition.generate(root, DAY, model="http://127.0.0.1:8080/v1/chat/completions")
                self.assertEqual(result["methods"], {"local model": 1})
                evidence = technical_evidence.load_evidence(root, URL, str(DAY))
                self.assertEqual([r["heading"] for r in evidence["outline"]], ["Memory placement", "Packing work"])
                markdown = technical_evidence.outline_markdown(evidence["outline"])
                card = next(root.glob("sources/*/*.md")).read_text()
                digest = (root / report["digest"]).read_text()
                self.assertIn(markdown, card)
                self.assertIn(markdown, digest)
                self.assertIn("storing paused requests’ cache blocks in host memory and grouping a batch to reduce padding", digest)
                self.assertEqual(build_pages.public_index(root)["items"][0]["outline"], evidence["outline"])
                # A preview can independently measure the new editor for an already curated revision.
                path = next(root.glob("evidence/*.json"))
                evidence["outline"][0]["body"] = "Previously reviewed finding."
                evidence["tags"] = ["Memory placement"]
                path.write_text(json.dumps(evidence))
                (root / report["digest"]).write_text(digest.replace("Paused requests keep their cache blocks in host memory.",
                                                                     "Previously reviewed finding."))
                edition.generate(root, DAY, model="http://127.0.0.1:8080/v1/chat/completions", preview=Path(preview))
                fresh = technical_evidence.load_evidence(Path(preview), URL, str(DAY))
                self.assertIn("Paused requests", fresh["outline"][0]["body"])
                self.assertEqual(fresh["tags"], ["Memory placement"])
                self.assertEqual(technical_evidence.load_evidence(root, URL, str(DAY)), evidence)

    def test_feed_only_and_unsourced_model_claims(self):
        with patch.object(editorial, "build_opener") as get:
            get.return_value.open.side_effect = OSError
            coverage, editing = editorial.edit(ITEM, None)
        self.assertEqual(coverage, "Feed excerpt")
        self.assertNotIn("outline", editing)
        with self.assertRaises(ValueError):
            reading_outline.grounded("The pool reduces the need for context caching for inactive sessions.",
                                     "Spare GPU memory joins the global pool for inactive sessions.")

    def test_abstract_redirect_cannot_supply_a_different_paper_revision(self):
        item = dict(ITEM, source="arxiv", url="https://arxiv.org/abs/2612.12345v1")
        newer = Response('<blockquote class="abstract">This later revision changes the scheduler implementation.</blockquote>')
        newer.geturl = lambda: item["url"].replace("v1", "v2")
        with patch.object(editorial, "build_opener") as opener:
            opener.return_value.open.side_effect = [OSError(), newer]
            self.assertEqual(editorial.passage(item), ("Feed excerpt", item["summary"]))

    def test_short_draft_cannot_borrow_numbers_or_reassign_measurements(self):
        parts = ["The scheduler splits batches across GPUs.", "Host utilization reaches 73% on 16 CPUs."]
        draft = dict(headline="Scheduler design", summary="The scheduler uses 16 GPUs.",
                     why="How are requests scheduled?", evidence=1)
        with self.assertRaisesRegex(ValueError, "unsupported number"):
            editorial.validate(draft, ITEM["title"], parts)
        with self.assertRaisesRegex(ValueError, "scoped evidence"):
            editorial.validate(dict(draft, evidence=2, summary="Throughput rises by 73%."), ITEM["title"], parts)

    def test_fallback_skips_math_markup_that_cannot_be_published_as_prose(self):
        passage = r"We propose a new algorithm for $\mathrm{GL}(5)$." + " The kernel groups requests by token count."
        draft = editorial.fallback(ITEM, passage, "Feed excerpt")
        self.assertEqual(draft["quote"], "The kernel groups requests by token count.")

    def test_release_headlines_and_excerpts_round_trip_through_pages(self):
        url = "https://github.com/vllm-project/vllm/releases/tag/v0.35.0rc2"
        item = dict(ITEM, source="vllm-releases", url=url, id=technical_evidence.evidence_id(url),
                    title="v0.35.0rc2: [XPU][CI]Fix the KV Connector path issue (#71451)")
        release = {"tag_name": "v0.35.0rc2", "html_url": url,
                   "body": "## Dispatch\nEach rank keeps a complete copy of the GPU cache.\n"
                           "## Packing\nThe scheduler groups incoming requests by their tensor length."}
        model = "http://127.0.0.1:8080/v1/chat/completions"
        for answers, mode in [(ValueError, "source excerpt"),
                              (["Each rank retains the entire GPU cache.", "Tensor length determines the batch."], "local model")]:
            with self.subTest(mode=mode), patch.object(editorial, "github_json", return_value=release), \
                 patch.object(editorial, "reading_fields", side_effect=ValueError), \
                 patch.object(editorial, "reading_sentence", side_effect=answers):
                coverage, draft = editorial.edit(item, model)
                self.assertEqual(draft["mode"], mode)
                self.assertEqual(len(draft["outline"]), 2)
                card, block = edition.make_entry(item, draft, coverage, edition.source_path(DAY, item))
                self.assertIn("71451", card)
                public = build_pages.parse_edition(f"# AI infrastructure reading brief · {DAY}\n\n{block}", DAY)
                self.assertEqual(public.items[0].title, "v0.35.0rc2: XPU CI Fix the KV Connector path issue")

    def test_distinct_metrics_modality_predicates_and_qualifiers_survive_editing(self):
        examples = [
            ("The fused kernel proves correctness for each routed row.",
             "The fused kernel ensures accuracy for each routed row."),
            ("The engine needs a fused MoE GPU kernel for execution.",
             "The engine needs a multi-precision model parallel GPU kernel for execution."),
            ("The algorithm uses joint scoring to advance sessions while keeping first-token latency low.",
             "The algorithm advances sessions by minimizing first-token latency with joint scoring."),
            ("For example, serving a memory-intensive request first can displace a reusable KV cache.",
             "The authors describe serving a memory-intensive request first."),
            ("The bug leaves the routing metadata unchanged but zeroes the final computed row.",
             "The bug alters the routing metadata and zeroes the final computed row."),
            ("Run the matching wrapper and save stdout and stderr separately.",
             "Save stdout and stderr separately and run the matching wrapper."),
        ]
        for source, note in examples:
            with self.subTest(source=source), self.assertRaises(ValueError):
                reading_outline.grounded(note, source)

    def test_only_complete_source_sentences_survive_inline_math(self):
        parser = reading_outline.ArticleHTML(URL)
        parser.feed('<article><h2>Measurements</h2><p>The measured throughput increases by up to '
                    '<math><mn>4</mn></math>. Each GPU caches the complete input for the next batch.</p>'
                    '<h2>Get started evaluating node health</h2><p>The project lists its bug report guidelines '
                    'and requirements for contributors.</p></article>')
        parser.close()
        self.assertEqual(len(parser.sections()), 1)
        self.assertEqual(parser.sections()[0].paragraphs, ["Each GPU caches the complete input for the next batch."])

    def test_trusted_tag_comparison_excludes_neighboring_repository(self):
        repo = "flashinfer-ai/flashinfer"
        sha = "a" * 40
        item = dict(ITEM, source="flashinfer-releases", url=f"https://github.com/{repo}/releases/tag/v1.2rc3")
        result = {"status": "ahead", "base_commit": {"sha": sha}, "merge_base_commit": {"sha": sha},
                  "commits": [{"sha": sha, "html_url": f"https://github.com/{repo}/commit/{sha}",
                               "commit": {"message": "perf(kernels): coalesce cache reads across adjacent GPU blocks"}},
                              {"sha": sha, "html_url": f"https://github.com/other/project/commit/{sha}",
                               "commit": {"message": "fix(kernel): an unrelated and untrusted change"}}]}
        missing = HTTPError(item["url"], 404, "Not Found", None, None)
        with patch.object(editorial, "github_json", side_effect=[missing, result]) as get:
            capture = {}
            coverage, text = editorial.passage(item, material=capture)
            self.assertEqual(coverage, "Upstream commit comparison")
            self.assertIn("coalesce", text)
            self.assertNotIn("untrusted", text)
            self.assertIn("v1.2rc2...v1.2rc3", get.call_args.args[0])
            self.assertEqual(capture["sections"][0].url, f"https://github.com/{repo}/commit/{sha}")
        result["status"] = "diverged"
        self.assertEqual(reading_outline.commit_notes(result, repo), ("", []))

    def test_comparison_link_must_target_exact_repo_and_tag(self):
        url = "https://github.com/sgl-project/sglang/releases/tag/v2"
        item = dict(ITEM, source="sglang-releases", url=url, summary="v2")
        release = {"tag_name": "v2", "html_url": url, "body": "**Full Changelog**: https://github.com/other/repo/compare/v1...v2"}
        with patch.object(editorial, "github_json", return_value=release) as get:
            self.assertEqual(editorial.passage(item), ("Title and link only", ""))
            self.assertEqual(get.call_count, 1)


if __name__ == "__main__":
    unittest.main()
