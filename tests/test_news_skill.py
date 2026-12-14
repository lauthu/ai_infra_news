"""The installed Skill must work without the parent repository or a live endpoint."""
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import build_pages


SKILL = Path(__file__).resolve().parents[1] / "skills/ai-infra-news"
spec = importlib.util.spec_from_file_location("skill_snapshot", SKILL / "scripts/snapshot.py")
snapshot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snapshot)


def fixture():
    old = dict(id="abc", date="2026-12-10", edition="2026-12-10", title="Prefix placement",
               original_url="https://arxiv.org/abs/2612.17777v1", permalink="2026-12-10/#item-abc",
               summary="Discarded claim", tags=["Earlier"], metrics=[{"value": 100.25}],
               review={"summary": "Offloading across PCIe", "tags": ["KV Cache"], "reviewed_on": "2026-12-14"})
    new = dict(old, edition="2026-12-12", date="2026-12-12", title="Unreviewed revision",
               original_url="https://arxiv.org/abs/2612.17777v2", permalink="2026-12-12/#item-abc")
    del new["review"]
    study = dict(id="def", title="Load balancing", date="2026-12-14", edition="study-2026-12-14", permalink="study/def/",
                 original_url="https://example.org/paper", evidence_url="https://example.org/paper.pdf",
                 source_type="study", venue="OSDI", venue_year=2026, tags=["LLM Serving", "KV Cache"],
                 coverage="paper", problem="Expensive misses", mechanism="Prefetching", result="32.6 ms",
                 limits="Single GPU", result_page=7)
    current = {r["id"]: dict(edition=r["edition"], permalink=r["permalink"], reviewed=True,
                             reading="review" if "review" in r else "record") for r in [old, study]}
    return {"schema_version": 1, "items": [new, old], "study": {"papers": [study]}, "current": current}


class Response(io.BytesIO):
    status = 200
    headers = {"ETag": 'W/"123"'}

    def geturl(self):
        return snapshot.URL


class SkillTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.env = {"AI_INFRA_NEWS_CACHE": str(self.root / "cache")}
        env = patch.dict(os.environ, self.env)
        env.start()
        self.addCleanup(env.stop)
        self.args = SimpleNamespace(command="search", index=None, offline=False)
        self.data = fixture()

    def run_cli(self, *args):
        script = self.root / "installed skill/scripts/news.py"
        if not script.exists():
            shutil.copytree(SKILL, script.parent.parent)
        command = [sys.executable, "-B", "-S", str(script), *args]
        return json.loads(subprocess.check_output(command, cwd=self.root))["result"]

    def test_cache_revalidation_and_offline(self):
        with patch.object(snapshot, "urlopen", return_value=Response(json.dumps(self.data).encode())) as http:
            self.assertEqual(snapshot.load(self.args)[1]["state"], "downloaded")
            self.assertEqual(snapshot.load(self.args)[1]["state"], "cached")
            http.assert_called_once()
            self.assertEqual(http.call_args.args[0].full_url, snapshot.URL)
            self.args.command = "sync"
            http.side_effect = HTTPError(snapshot.URL, 304, "Unchanged", {}, io.BytesIO())
            self.assertEqual(snapshot.load(self.args)[1]["state"], "unchanged")
            self.assertEqual(http.call_args.args[0].get_header("If-none-match"), 'W/"123"')
        self.assertEqual(self.run_cli("--offline", "status")["sources"], 2)
        self.assertEqual(self.run_cli("--offline", "search", "PCIe")[0]["id"], "abc")

    def test_changed_etag_replaces_the_complete_snapshot(self):
        path = snapshot.cache_file()
        snapshot.save(path, {"index": self.data, "etag": '"old"', "checked": 0})
        newer = fixture()
        newer["items"][1]["review"]["summary"] = "Revised evidence"
        with patch.object(snapshot, "urlopen", return_value=Response(json.dumps(newer).encode())) as http:
            data, meta = snapshot.load(self.args)
            self.assertEqual(http.call_args.args[0].get_header("If-none-match"), '"old"')
        self.assertEqual(meta["state"], "downloaded")
        self.assertEqual(data, newer)
        self.assertEqual(self.run_cli("--offline", "get", "abc")["summary"], "Revised evidence")

    def test_failure_preserves_cache_and_surfaces_staleness(self):
        path = snapshot.cache_file()
        snapshot.save(path, {"index": self.data, "checked": 0})
        before = path.read_bytes()
        invalid = dict(self.data, current={})
        for failure in (TimeoutError("timeout"), Response(b"bad"), Response(json.dumps(invalid).encode())):
            with patch.object(snapshot, "urlopen", side_effect=[failure]), patch("sys.stderr", io.StringIO()):
                self.assertEqual(snapshot.load(self.args)[1]["state"], "stale")
            self.assertEqual(path.read_bytes(), before)
        self.args.command = "sync"
        with patch.object(snapshot, "urlopen", side_effect=TimeoutError()), self.assertRaises(ValueError):
            snapshot.load(self.args)

    def test_offline_without_valid_snapshot_never_downloads(self):
        self.args.offline = True
        with patch.object(snapshot, "urlopen") as http:
            with self.assertRaisesRegex(ValueError, "No valid local cache"):
                snapshot.load(self.args)
            http.assert_not_called()

    def test_published_review_wins_before_search(self):
        path = self.root / "index.json"
        path.write_text(json.dumps(self.data))
        def run(*args):
            return self.run_cli("--index", str(path), *args)
        self.assertFalse(run("search", "Discarded"))
        self.assertFalse(run("search", "revision"))
        self.assertFalse(run("search", "100.25"))
        self.assertEqual(run("search", "2612.17777 PCIe")[0]["id"], "abc")
        self.assertNotIn("metrics", run("get", "abc"))
        self.assertEqual(run("get", "abc", "--edition", "2026-12-10")["metrics"][0]["value"], 100.25)
        self.assertEqual([r["current"] for r in run("history", "abc")], [False, True])
        self.assertFalse(snapshot.cache_file().exists())

    def test_related_topic_and_evidence_filter(self):
        path = self.root / "index.json"
        path.write_text(json.dumps(self.data))
        hits = self.run_cli("--index", str(path), "study", "prefetch", "--venue", "OSDI", "--year", "2026",
                            "--topic", "KV Cache", "--coverage", "paper")
        self.assertEqual([h["id"] for h in hits], ["def"])
        self.assertEqual(hits[0]["link"], snapshot.SITE + "study/def/")
        self.assertNotIn("result", hits[0])
        self.assertEqual(self.run_cli("--index", str(path), "get", "def")["result_page"], 7)
        self.assertFalse(self.run_cli("--index", str(path), "study", "--coverage", "abstract"))

    def test_unreviewed_fallback_is_explicit_and_can_be_excluded(self):
        self.data["items"] = self.data["items"][:1]
        entry = self.data["items"][0]
        self.data["current"]["abc"].update(edition=entry["edition"], permalink=entry["permalink"],
                                            reviewed=False, reading="record")
        snapshot.save(snapshot.cache_file(), {"index": self.data, "checked": 1})
        self.assertFalse(self.run_cli("--offline", "get", "abc")["reviewed"])
        self.assertFalse(self.run_cli("--offline", "search", "revision", "--reviewed-only"))
        self.assertEqual(self.run_cli("--offline", "search", "revision")[0]["id"], "abc")

    def test_live_schema_from_local_publisher(self):
        data = build_pages.public_index(SKILL.parents[1])
        snapshot.validate(data)
        path = self.root / "index.json"
        path.write_text(json.dumps(data))
        info = self.run_cli("--index", str(path), "status")
        self.assertEqual(info["sources"], len(data["current"]))
