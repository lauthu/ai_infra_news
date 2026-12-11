from datetime import date
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import notify


DAY = date(2026, 12, 11)
SHA = "a" * 40
REPO = "reader/news"
INFO = {"private": False, "full_name": REPO, "owner": {"type": "User", "login": "reader"}}
DIGEST = """---
date: 2026-12-11
---
# AI infra today

A new scheduler. [Source note](../sources/2026-12/new.md#results) · [Paper](https://arxiv.org/abs/1)
"""
ISSUE_URL = "https://github.com/reader/news/issues/4"


class NotificationTests(unittest.TestCase):
    def test_creates_single_assigned_issue_from_remote_digest(self):
        calls = []
        created = {}

        def api(route, **kwargs):
            calls.append((route, kwargs))
            if route == f"repos/{REPO}":
                return INFO
            if "/contents/" in route:
                self.assertEqual(route, f"repos/{REPO}/contents/digests/{DAY}.md?ref={SHA}")
                self.assertEqual(kwargs, {"raw": True})
                return DIGEST
            if kwargs.get("paginate"):
                self.assertIn("state=all", route)
                return [[]]
            if "data" in kwargs:
                created.update(kwargs["data"])
                return {"number": 4}
            return {"user": {"login": notify.BOT}, "assignees": [{"login": "reader"}],
                    "body": created["body"], "html_url": ISSUE_URL}

        with patch.object(notify, "api", api):
            self.assertEqual(notify.deliver(REPO, DAY, SHA), ISSUE_URL)
        self.assertEqual(created["assignees"], ["reader"])
        self.assertIn("@reader", created["body"])
        self.assertIn(f"https://github.com/{REPO}/blob/{SHA}/sources/2026-12/new.md#results", created["body"])
        self.assertIn("(https://arxiv.org/abs/1)", created["body"])
        self.assertNotIn("date: 2026", created["body"])
        self.assertEqual(len(calls), 5)

    def test_closed_issue_is_reused_and_wrong_repo_is_rejected(self):
        old_commit = "b" * 40
        _, old = notify.issue_details(REPO, "reader", DAY, old_commit, DIGEST)
        previous = {"user": {"login": notify.BOT}, "body": old["body"], "number": 4,
                    "assignees": [{"login": "Reader"}], "state": "closed", "title": "Renamed", "html_url": ISSUE_URL}
        for legacy in (False, True):
            with self.subTest(legacy=legacy):
                existing = dict(previous)
                responses = [INFO, DIGEST, [[existing]]]
                if legacy:
                    # The first hosted issue has just the date marker and an archive link.
                    existing["body"] = existing["body"].replace(f"<!-- news-sha256:{notify.digest_hash(DIGEST)} -->\n", "")
                    responses.append(DIGEST)
                with patch.object(notify, "api", side_effect=responses) as api:
                    self.assertEqual(notify.deliver(REPO, DAY, SHA), ISSUE_URL)
                    self.assertFalse(any("data" in call.kwargs for call in api.call_args_list))
                    if legacy:
                        self.assertEqual(api.call_args.args[0], f"repos/{REPO}/contents/digests/{DAY}.md?ref={old_commit}")
        with patch.object(notify, "api", return_value={**INFO, "full_name": "another/repo"}) as api:
            with self.assertRaises(ValueError):
                notify.deliver(REPO, DAY, SHA)
            self.assertEqual(api.call_count, 1)
        with self.assertRaises(ValueError):
            notify.archive_link(REPO, SHA, "../../outside.md", DAY)

    def test_legacy_digest_correction_updates_same_issue_without_reopening(self):
        old_commit = "b" * 40
        _, old = notify.issue_details(REPO, "reader", DAY, old_commit, DIGEST)
        changed_digest = DIGEST.replace("A new scheduler", "A corrected result")
        previous = {"user": {"login": notify.BOT}, "number": 4, "html_url": ISSUE_URL,
                    "title": "My title", "state": "closed", "assignees": [{"login": "reader"}],
                    "body": old["body"].replace(f"<!-- news-sha256:{notify.digest_hash(DIGEST)} -->\n", "")}
        corrected = notify.issue_details(REPO, "reader", DAY, SHA, changed_digest)[1]["body"]
        with patch.object(notify, "api", side_effect=[INFO, changed_digest, [[previous]], DIGEST, {},
                                                     {**previous, "body": corrected}]) as api:
            self.assertEqual(notify.deliver(REPO, DAY, SHA), ISSUE_URL)
            writes = [c for c in api.call_args_list if "data" in c.kwargs]
            self.assertEqual(len(writes), 1)
            self.assertEqual(writes[0].args, (f"repos/{REPO}/issues/4",))
            self.assertEqual(writes[0].kwargs, {"method": "PATCH", "data": {"body": corrected}})

    def test_assignment_repair_preserves_other_assignees_and_title_fallback_repairs_marker(self):
        marker, payload = notify.issue_details(REPO, "reader", DAY, SHA, DIGEST)
        original = {"user": {"login": notify.BOT}, "title": payload["title"], "body": payload["body"],
                    "assignees": [{"login": "colleague"}], "state": "open", "number": 4, "html_url": ISSUE_URL}
        for missing_marker in (True, False):
            with self.subTest(missing_marker=missing_marker):
                issue = {**original, "body": "Missing delivery marker" if missing_marker else original["body"]}
                responses = [INFO, DIGEST, [[issue]]]
                if missing_marker:
                    responses.append({})
                responses.extend([{}, {**original, "assignees": original["assignees"] + [{"login": "reader"}]}])
                with patch.object(notify, "api", side_effect=responses) as api:
                    self.assertEqual(notify.deliver(REPO, DAY, SHA), ISSUE_URL)
                    writes = [c for c in api.call_args_list if "data" in c.kwargs]
                    self.assertEqual(len(writes), 1 + int(missing_marker))
                    self.assertEqual(writes[-1].args, (f"repos/{REPO}/issues/4/assignees",))
                    self.assertEqual(writes[-1].kwargs, {"data": {"assignees": ["reader"]}})
                    if missing_marker:
                        self.assertIn(marker, writes[0].kwargs["data"]["body"])

    def test_only_regular_editorial_markdown_can_be_published(self):
        def change(path, status="A", mode="100644"):
            old = "100644" if status == "M" else "000000"
            return f":{old} {mode} 0000000 abcdef0 {status}\0{path}\0".encode()
        digest = change(f"digests/{DAY}.md")
        note = change("sources/2026-12/abc.md")
        topic = change("topics/gpu-kernels.md", "M")
        notify.check_staged(DAY, digest + note + topic)
        for extra in (change("scripts/edition.py"), change("topics/new.md"),
                      change("sources/2026-12/existing.md", "M"), change("sources/2026-12/link.md", mode="120000")):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                notify.check_staged(DAY, digest + extra)
        with self.assertRaises(ValueError):
            notify.check_staged(DAY, note)


if __name__ == "__main__":
    unittest.main()
