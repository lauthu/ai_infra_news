import json
import sqlite3
import tempfile
import threading
import unittest
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

from scripts import check, collect, edition, editorial


DAY = date(2026, 12, 11)
ITEM = {"id": "a" * 24, "title": "Batching @reader [example]", "source": "vllm-blog",
        "published": "2026-12-10T02:00:00Z", "updated": "2026-12-10T02:00:00Z",
        "url": "https://vllm.ai/blog/batching", "summary": "The scheduler batches matching requests.",
        "topics": ["Inference serving and scheduling"]}
DRAFT = {"headline": "Batching improves request scheduling", "summary": "The scheduler batches matching requests.",
         "why": "Matching requests can use one batch.", "quote": "batches matching requests", "mode": "local model"}


class EditionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        network = patch.object(edition.technical_evidence, "build_opener",
                               side_effect=AssertionError("Edition fixtures must stay offline"))
        network.start()
        self.addCleanup(network.stop)
        self.digest = self.root / "digests" / f"{DAY}.md"
        self.digest.parent.mkdir()
        self.topic = self.root / "topics/serving-scheduling.md"
        self.topic.parent.mkdir()
        self.topic.write_text("# Serving\n\n" + edition.MARK + "\n\n## Reader notes\n\nMy own note.\n")
        self.content = self.topic.read_text()
        self.report = {"digest": "digests/2026-12-11.md", "status": "ready", "candidates": [ITEM]}

    def run_edition(self, **kw):
        with patch.object(edition.brief, "select", return_value=self.report), \
             patch.object(edition, "show_feed_coverage", return_value="Failed feeds: none."), \
             patch.object(editorial, "edit", return_value=("Publisher abstract", DRAFT)):
            return edition.generate(self.root, DAY, **kw)

    def test_paths_links_edits_and_existing_day(self):
        (self.digest.parent / f"{DAY}.first.md").write_text("# Earlier edition")
        result = self.run_edition()
        self.assertEqual(result["methods"], {"local model": 1})
        card, = (self.root / "sources").rglob("*.md")
        digest = self.digest.read_text()
        self.assertIn(f"../{card.relative_to(self.root)}", digest)
        self.assertIn("../topics/serving-scheduling.md", digest)
        self.assertIn(f"{DAY}.first.md", digest)
        self.assertIn("＠reader", card.read_text())
        evidence = edition.technical_evidence.load_evidence(self.root, ITEM["url"], str(DAY))
        self.assertEqual(evidence["source_url"], ITEM["url"])
        self.assertEqual(evidence["analysis"], DRAFT["why"])
        self.assertIn("My own note.", self.topic.read_text())
        self.assertEqual(self.topic.read_text().split(edition.MARK)[1], self.content.split(edition.MARK)[1])
        with patch.object(editorial, "edit", side_effect=AssertionError):
            self.assertEqual(edition.generate(self.root, DAY)["status"], "existing_digest")
        self.assertEqual(self.digest.read_text(), digest)

    def test_failed_generation_leaves_notes_unchanged(self):
        with patch.object(edition.brief, "select", return_value=self.report), \
             patch.object(edition, "show_feed_coverage", return_value=""), \
             patch.object(editorial, "edit", side_effect=ValueError("bad input")):
            with self.assertRaises(ValueError):
                edition.generate(self.root, DAY)
        self.assertFalse(self.digest.exists())
        self.assertFalse((self.root / "sources").exists())
        self.assertEqual(self.topic.read_text(), self.content)

    def test_failed_digest_write_rolls_back_cards_topics_and_evidence_then_retries(self):
        write = edition.atomic_write

        def interrupted(path, text):
            if path == self.digest:
                raise OSError("interrupted before digest")
            write(path, text)

        with patch.object(edition, "atomic_write", side_effect=interrupted):
            with self.assertRaisesRegex(OSError, "interrupted"):
                self.run_edition()
        self.assertFalse(self.digest.exists())
        self.assertFalse(list(self.root.glob("sources/*/*.md")))
        self.assertFalse(list(self.root.glob("evidence/*.json")))
        self.assertEqual(self.topic.read_text(), self.content)
        self.assertEqual(self.run_edition()["status"], "written")
        self.assertEqual(self.topic.read_text().count("[Source note]"), 1)

    def test_reader_edit_during_generation_is_preserved(self):
        commit = edition.write_edition

        def concurrent_edit(*args):
            self.topic.write_text(self.content + "New annotation.\n")
            commit(*args)

        with patch.object(edition, "write_edition", side_effect=concurrent_edit):
            with self.assertRaisesRegex(ValueError, "Archive changed"):
                self.run_edition()
        self.assertIn("New annotation.", self.topic.read_text())
        self.assertFalse(self.digest.exists())
        self.assertFalse(list(self.root.glob("sources/*/*.md")))

    def test_public_edit_isolates_deferred_items_and_escapes_reserved_headings(self):
        def blog(slug):
            return collect.item("vllm-blog", "Article", "https://vllm.ai/blog/" + slug, "",
                                ITEM["published"], ITEM["updated"])
        good, bad, reserved = blog("good"), blog("bad"), blog("reserved")
        inbox = collect.item("inbox", "Other site", "https://example.org/article", "", "", "")
        self.report.update(candidates=[good, bad, reserved], deferred_public=[inbox["id"]])
        drafts = [DRAFT, dict(DRAFT, summary="See [unknown link]."), dict(DRAFT, headline="Coverage")]
        with patch.object(edition.brief, "select", return_value=self.report), \
             patch.object(edition, "show_feed_coverage", return_value=""), \
             patch.object(editorial, "edit", side_effect=[("Publisher abstract", d) for d in drafts]):
            result = edition.generate(self.root, DAY, public=True)
        self.assertEqual(result["candidates"], 2)
        self.assertEqual(result["deferred_public"], [inbox["id"], bad["id"]])
        self.assertEqual(check.public_archive_errors(self.root), [])
        # A macOS preview under /tmp can be reached through a symlink to /private/tmp.
        with tempfile.TemporaryDirectory() as tmp:
            alias = Path(tmp) / "preview"
            alias.symlink_to(self.root, target_is_directory=True)
            self.assertEqual(check.public_edition_errors(alias, DAY), [])
        self.assertIn("## vLLM Blog — Coverage", self.digest.read_text())
        self.assertEqual(len(list(self.root.glob("evidence/*.json"))), 2)
        self.assertEqual(len(list(self.root.glob("sources/*/*.md"))), 2)
        self.digest.write_text(self.digest.read_text().replace("## vLLM Blog — Coverage", "## Coverage"))
        self.assertIn("source cards differ", " ".join(check.public_edition_errors(self.root, DAY)))

    def test_mutable_source_cannot_be_relinked_to_a_different_day(self):
        item = collect.item("vllm-blog", "Cache", ITEM["url"], "", ITEM["published"], ITEM["updated"])
        self.report["candidates"] = [item]
        self.run_edition(public=True)
        card = edition.source_path(DAY, item)
        older = edition.source_path(date(2026, 12, 10), item)
        (self.root / older).write_text((self.root / card).read_text())
        self.digest.write_text(self.digest.read_text().replace(card, older))
        self.assertIn("wrong edition", " ".join(check.public_archive_errors(self.root)))

    def test_same_day_paper_revisions_are_distinct_and_links_must_match(self):
        (self.root / "README.md").write_text("# Reading archive")
        paper = "https://arxiv.org/abs/2612.16206"
        old = collect.item("arxiv", "Old", paper + "v1", "", ITEM["published"], ITEM["updated"])
        new = dict(old, url=paper + "v2", previous_card="sources/2026-11/old.md")
        previous = self.root / new["previous_card"]
        previous.parent.mkdir(parents=True)
        previous.write_text(edition.make_entry(old, DRAFT, "Publisher abstract", new["previous_card"])[0])
        self.report["candidates"] = [new]
        with patch.object(edition.technical_evidence, "paper_details", return_value={}):
            self.run_edition(public=True)
        current = self.root / edition.source_path(DAY, new)
        self.assertIn("[Previous revision](../2026-11/old.md)", current.read_text())
        self.assertEqual(list(check.check(self.root)), [])
        self.assertEqual(check.public_archive_errors(self.root), [])
        current.write_text(current.read_text().replace(paper + "v2", paper + "v1")
                           .replace(ITEM["updated"], "2026-12-11T03:00:00Z"))
        self.assertIn("Duplicate source revision", " ".join(check.check(self.root)))
        self.assertIn("cited source and revision", " ".join(check.public_archive_errors(self.root)))

    def test_preview_isolated_existing_material(self):
        self.digest.write_text("# Original")
        with tempfile.TemporaryDirectory() as dest:
            self.assertEqual(self.run_edition(preview=Path(dest))["status"], "written")
            self.assertTrue((Path(dest) / "digests/2026-12-11.md").is_file())
        self.assertEqual(self.digest.read_text(), "# Original")
        self.assertEqual(self.topic.read_text(), self.content)

    def test_benchmark_preview_cannot_inherit_reviewed_evidence(self):
        self.run_edition()
        sidecar, = (self.root / "evidence").glob("*.json")
        stored = json.loads(sidecar.read_text())
        stored["metrics"] = [dict(label="Reviewed only", value=7, unit="ms", baseline="Earlier",
                                  conditions="Hand checked", source_url=ITEM["url"])]
        sidecar.write_text(json.dumps(stored))
        with tempfile.TemporaryDirectory() as dest, \
             patch.object(edition, "published_selection", return_value=self.report):
            self.run_edition(preview=Path(dest), published_preview=True)
            fresh, = (Path(dest) / "evidence").glob("*.json")
            self.assertNotIn("metrics", json.loads(fresh.read_text()))
            self.assertEqual(stored, json.loads(sidecar.read_text()))

    def test_replay_one_id_never_changes_normal_selection(self):
        with self.assertRaisesRegex(ValueError, "requires --published-preview"):
            self.run_edition(preview_source=ITEM["id"])
        with tempfile.TemporaryDirectory() as dest, \
             patch.object(edition, "published_selection", return_value=self.report):
            self.report["candidates"].append(dict(ITEM, id="b" * 24))
            with self.assertRaisesRegex(ValueError, "one item"):
                self.run_edition(preview=Path(dest), published_preview=True, preview_source="c" * 24)
            result = self.run_edition(preview=Path(dest), published_preview=True, preview_source=ITEM["id"])
            self.assertEqual(result["candidates"], 1)
            self.assertEqual(len(self.report["candidates"]), 2)

    def test_published_preview_requires_the_exact_cached_revision(self):
        self.run_edition()
        (self.root / "config").mkdir()
        (self.root / "config/interests.json").write_text(json.dumps({
            "topics": {"Inference serving and scheduling": ["batching"]}}))
        (self.root / ".state").mkdir()
        db_path = self.root / ".state/news.sqlite3"
        with sqlite3.connect(db_path) as db:
            db.execute("CREATE TABLE items (id PRIMARY KEY, published, updated, url, source, title, summary)")
            db.execute("INSERT INTO items VALUES(:id,:published,:updated,:url,:source,:title,:summary)", ITEM)
        chosen = edition.published_selection(self.root, DAY)["candidates"]
        self.assertEqual([entry["id"] for entry in chosen], [ITEM["id"]])
        self.assertEqual(chosen[0]["topics"], ITEM["topics"])
        with sqlite3.connect(db_path) as db:
            db.execute("UPDATE items SET updated = '2026-12-12T12:00:00Z'")
        with self.assertRaisesRegex(ValueError, "missing or changed"):
            edition.published_selection(self.root, DAY)
        with self.assertRaisesRegex(ValueError, "requires a separate"):
            edition.generate(self.root, DAY, published_preview=True)

    def test_wechat_preview_requires_isolation_and_calls_the_normal_editor(self):
        self.digest.write_text("# Published")
        with self.assertRaisesRegex(ValueError, "requires a separate"):
            edition.generate(self.root, DAY, wechat_preview=True)
        item = dict(ITEM, source="wechat-tencent-tech", title="推理调度改进",
                    url="https://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA==&mid=1&idx=1&sn=" + "a"*32)
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            with self.assertRaisesRegex(ValueError, "either"):
                edition.generate(self.root, DAY, preview=output, published_preview=True, wechat_preview=True)
            with patch.object(edition.brief, "select", return_value=dict(self.report, candidates=[item])) as select, \
                 patch.object(edition, "show_feed_coverage", return_value=""), \
                 patch.object(editorial, "edit", return_value=("Attributed WeChat feed excerpt", DRAFT)) as edit:
                result = edition.generate(self.root, DAY, preview=output, wechat_preview=True)
            select.assert_called_once_with(self.root, DAY, ignore_existing=True, wechat_preview=True, accept_url=None)
            edit.assert_called_once_with(item, None)
            self.assertEqual(result["methods"], {"local model": 1})
            self.assertIn(DRAFT["summary"], (output / result["digest"]).read_text())
        self.assertEqual(self.digest.read_text(), "# Published")
        self.assertFalse((self.root / "sources").exists())

    def test_untrusted_inputs_and_multilingual_fallback(self):
        with self.assertRaises(ValueError):
            edition.source_path(DAY, dict(ITEM, id="../../outside"))
        for bad in ["http://127.0.0.1.evil.invalid:8080/v1/chat/completions",
                    "https://example.com/v1/chat/completions", "file:///etc/passwd"]:
            with self.assertRaises(ValueError):
                editorial.model_url(bad)
        self.assertFalse(editorial.approved("arxiv", "https://arxiv.org.evil.invalid/paper"))
        self.assertFalse(editorial.approved("sglang-releases", "https://github.com/other/repo/releases/a"))
        with self.assertRaises(ValueError):
            editorial.validate(dict(DRAFT, evidence=1, summary="The throughput grows 1000%."), ITEM["title"], [ITEM["summary"]])
        with self.assertRaises(ValueError):
            editorial.validate(dict(DRAFT, evidence=999), ITEM["title"], [ITEM["summary"]])
        item = dict(ITEM, title="推理调度改进", summary="关于新调度方法的一段中文简介。")
        with patch.object(editorial, "passage", return_value=("Feed excerpt", item["summary"])), \
             patch.object(editorial, "infer", side_effect=TimeoutError):
            _, text = editorial.edit(item, "http://127.0.0.1:8080/v1/chat/completions")
        self.assertEqual(text["mode"], "metadata")
        self.assertIn("English interpretation is pending", text["summary"])
        self.assertNotRegex(text["headline"] + text["summary"], editorial.CJK)
        self.assertEqual(text["quote"], "")

    def test_release_excerpt_leaves_mirror_links_out_of_digest_prose(self):
        release = {"title": "Release v0.7.7", "source": "flashinfer-releases"}
        mirror = "These highlights are also published at flashinfer.ai/releases."
        claim = "The release adds a small-page attention kernel."
        self.assertEqual(editorial.fallback(release, mirror + " " + claim, "Feed excerpt")["quote"], claim)
        self.assertEqual(editorial.fallback(release, mirror, "Feed excerpt")["mode"], "metadata")

    def test_throughput_without_conditions_cannot_displace_a_mechanism(self):
        for unit in ["requests/s", "req/s", "requests per second", "QPS"]:
            sample = f"The authors report 5.903 versus 5.910 {unit}. The scheduler groups similar requests."
            self.assertEqual(editorial.fallback(ITEM, sample, "Feed excerpt")["quote"],
                             "The scheduler groups similar requests.")

    def test_no_candidates_does_not_make_an_empty_digest(self):
        with patch.object(edition.brief, "select", return_value=dict(self.report, status="no_candidates", candidates=[])):
            self.assertEqual(edition.generate(self.root, DAY)["status"], "no_candidates")
        self.assertFalse(self.digest.exists())

    def test_deferred_wechat_can_be_previewed_then_retried_without_an_archive_marker(self):
        item = dict(ITEM, source="wechat-tencent-tech", title="推理调度改进",
                    url="https://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA==&mid=1&idx=1&sn=" + "a"*32)
        failed = ("Title and link only", editorial.fallback(item, "", "Title and link only"))
        with patch.object(edition.brief, "select", return_value=dict(self.report, candidates=[item])), \
             patch.object(edition, "show_feed_coverage", return_value=""):
            with patch.object(editorial, "edit", return_value=failed):
                result = edition.generate(self.root, DAY)
                self.assertEqual((result["status"], result["deferred_wechat"], result["candidates"]), ("deferred", 1, 0))
                for path in (self.digest, self.root / "sources", self.root / "evidence"):
                    self.assertFalse(path.exists())
                self.assertEqual(self.topic.read_text(), self.content)
                with tempfile.TemporaryDirectory() as dest:
                    preview = edition.generate(self.root, DAY, preview=Path(dest), wechat_preview=True)
                    self.assertEqual(preview["methods"], {"metadata": 1})
                    self.assertIn("English interpretation is pending", (Path(dest) / preview["digest"]).read_text())
            with patch.object(editorial, "edit", return_value=("Verified WeChat article text", DRAFT)):
                retried = edition.generate(self.root, DAY)
            self.assertEqual((retried["status"], retried["deferred_wechat"], retried["candidates"]), ("written", 0, 1))
            self.assertIn(DRAFT["summary"], self.digest.read_text())

    def test_mixed_edition_keeps_only_publishable_cards(self):
        skipped = dict(ITEM, id="b"*24, title="中文材料", source="wechat-paperweekly")
        failed = ("Attributed WeChat feed excerpt", editorial.fallback(skipped, "关于算子的材料。", "Feed excerpt"))
        with patch.object(edition.brief, "select", return_value=dict(self.report, candidates=[skipped, ITEM])), \
             patch.object(edition, "show_feed_coverage", return_value=""), \
             patch.object(editorial, "edit", side_effect=[failed, ("Publisher abstract", DRAFT)]):
            result = edition.generate(self.root, DAY)
        self.assertEqual((result["status"], result["candidates"], result["deferred_wechat"]), ("written", 1, 1))
        self.assertEqual(result["methods"], {"local model": 1})
        self.assertFalse((self.root / edition.source_path(DAY, skipped)).exists())
        self.assertNotIn("English interpretation is pending", self.digest.read_text())

    def test_loopback_chat_contract(self):
        received = {}

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                received["path"] = self.path
                received["auth"] = self.headers.get("Authorization")
                received["payload"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                fields = {k: DRAFT[k] for k in ("headline", "summary", "why")}
                response = json.dumps({"choices": [{"message": {"content": json.dumps(dict(fields, evidence=1))}}]}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(response)))
                self.end_headers()
                self.wfile.write(response)

            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = threading.Thread(target=server.handle_request, daemon=True)
            worker.start()
            url = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
            self.assertEqual(editorial.infer(ITEM, ITEM["summary"], url), dict(DRAFT, quote=ITEM["summary"]))
            worker.join(timeout=2)
        self.assertIsNone(received["auth"])
        self.assertEqual(received["path"], "/v1/chat/completions")
        self.assertEqual(received["payload"]["model"], "local")
        source_data = json.loads(received["payload"]["messages"][1]["content"])
        self.assertEqual(source_data, {"title": ITEM["title"], "passages": {"1": ITEM["summary"]}})
        self.assertEqual(received["payload"]["response_format"]["type"], "json_schema")

    def test_rejects_near_copy_and_unqualified_claims(self):
        source = "The new library groups incoming requests into batches matching their memory use and available decode capacity."
        prose = dict(DRAFT, evidence=1)
        with self.assertRaisesRegex(ValueError, "verbatim"):
            editorial.validate(dict(prose, summary=source), ITEM["title"], [source])
        with self.assertRaisesRegex(ValueError, "attribution"):
            editorial.validate(dict(prose, summary="This is the first complete system for batching."),
                               ITEM["title"], [source])
        with self.assertRaisesRegex(ValueError, "as a model"):
            editorial.validate(dict(prose, why="This supports the FlashInfer model."), ITEM["title"], [source])


if __name__ == "__main__":
    unittest.main()
