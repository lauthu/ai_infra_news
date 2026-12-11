"""Validate the editorial changes and deliver a commit-pinned edition as a repository issue."""

import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import PurePosixPath
import posixpath
import re
import subprocess
from urllib.parse import quote, unquote, urlsplit

TOPIC_FILES = {
    "topics/serving-scheduling.md", "topics/kv-cache-decoding.md", "topics/gpu-kernels.md",
    "topics/generative-recommendation.md", "topics/distributed-training.md", "topics/clusters-storage.md",
}
LINK = re.compile(r"\]\((<[^>]+>|[^\s)]+)\)")
BOT = "github-actions[bot]"


def check_staged(day, raw):
    digest = f"digests/{day}.md"
    changed = set()
    fields = raw.split(b"\0")
    for meta, filename in zip(fields[::2], fields[1::2]):
        old_mode, new_mode, _, _, status = meta.decode("ascii").split()
        name = filename.decode("utf-8")
        note = re.fullmatch(r"sources/[0-9]{4}-[0-9]{2}/[A-Za-z0-9][A-Za-z0-9._-]*\.md", name)
        supplement = re.fullmatch(rf"evidence/[a-f0-9]{{24}}(?:\.(?:v[1-9][0-9]*|{day}(?:-first)?))?\.json", name)
        regular = new_mode == "100644" and old_mode in (":000000", ":100644")
        if not regular or not ((name == digest or note or supplement) and status == "A" or
                               name in TOPIC_FILES and status in ("A", "M")):
            raise ValueError(f"Unexpected editorial change: {status} {name}")
        changed.add(name)
    if digest not in changed:
        raise ValueError(f"Edition is missing {digest}")


def archive_link(repo, commit, target, day):
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return target
    decoded = unquote(parts.path)
    path = posixpath.normpath(posixpath.join("digests", decoded)) if decoded else f"digests/{day}.md"
    if PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts:
        raise ValueError(f"Link outside the archive: {target}")
    link = f"https://github.com/{repo}/blob/{commit}/{quote(path, safe='/')}"
    if parts.query:
        link += "?" + parts.query
    if parts.fragment:
        link += "#" + parts.fragment
    return link


def digest_hash(digest):
    return hashlib.sha256(digest.encode("utf-8")).hexdigest()


def issue_details(repo, owner, day, commit, digest):
    checksum = f"<!-- news-sha256:{digest_hash(digest)} -->"
    # YAML properties belong in the Git archive; the issue shows the readable edition.
    digest = re.sub(r"\A---\r?\n.*?\r?\n---(?:\r?\n|$)", "", digest, count=1, flags=re.S)
    text = LINK.sub(lambda m: "](" + archive_link(repo, commit, m[1].strip("<>"), day) + ")", digest).strip()
    marker = f"<!-- news-digest:{day} -->"
    url = archive_link(repo, commit, "", day)
    return marker, {
        "title": f"AI infrastructure digest · {day}",
        "assignees": [owner],
        "body": f"{marker}\n{checksum}\n\n@{owner}, your [archived English edition]({url}) is ready.\n\n{text}\n",
    }


def api(endpoint, *, data=None, method="POST", paginate=False, raw=False):
    command = ["gh", "api"]
    if paginate:
        command += ["--paginate", "--slurp"]
    if raw:
        command += ["-H", "Accept: application/vnd.github.raw+json"]
    if data is not None:
        command += ["--method", method, "--input", "-"]
    output = subprocess.check_output(command + [endpoint], text=True,
                                     input=json.dumps(data) if data is not None else None)
    return output if raw else json.loads(output)


def same_edition(body, marker, repo, day, commit, digest):
    # Current issues identify the digest bytes independently of unrelated main-branch changes.
    header = body.splitlines()[:2]
    if marker not in header:
        return False
    for line in header:
        checksum = re.fullmatch(r"<!-- news-sha256:([0-9a-f]{64}) -->", line)
        if checksum:
            return checksum[1] == digest_hash(digest)

    # Older deliveries predate checksums. Only trust a pin to this same repository and date.
    legacy = re.search(r"\[archived English edition\]\(https://github\.com/" + re.escape(repo)
                       + r"/blob/([0-9a-f]{40})/digests/" + re.escape(str(day)) + r"\.md\)",
                       "\n".join(body.splitlines()[:5]))
    if not legacy:
        return False
    return legacy[1] == commit or api(f"repos/{repo}/contents/digests/{day}.md?ref={legacy[1]}", raw=True) == digest


def owner_assigned(issue, owner):
    return any(a["login"].casefold() == owner.casefold() for a in issue["assignees"])


def deliver(repo, day, commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("A full published Git commit is required")
    base = f"repos/{repo}"
    info = api(base)
    if info["full_name"].casefold() != repo.casefold() or info["owner"]["type"] != "User":
        raise ValueError("Delivery requires the specified personal repository")
    owner = info["owner"]["login"]
    # Read the published content before checking or creating a notification.
    digest = api(f"{base}/contents/digests/{day}.md?ref={commit}", raw=True)
    marker, payload = issue_details(repo, owner, day, commit, digest)
    pages = api(f"{base}/issues?state=all&creator=github-actions%5Bbot%5D&per_page=100", paginate=True)
    issues = [issue for page in pages for issue in page
              if "pull_request" not in issue and issue["user"]["login"] == BOT]
    existing = next((issue for issue in issues if marker in (issue["body"] or "").splitlines()[:2]), None)
    if existing is None:
        # Older or manually edited issues can also be found by day-specific title.
        existing = next((issue for issue in issues if issue["title"] == payload["title"] and
                         "<!-- news-digest:" not in (issue["body"] or "").split("\n\n", 1)[0]), None)

    expected_body = None
    if existing is None:
        created = api(base + "/issues", data=payload)
        endpoint = f"{base}/issues/{created['number']}"
        expected_body = payload["body"]
    else:
        endpoint = f"{base}/issues/{existing['number']}"
        changed = not same_edition(existing["body"] or "", marker, repo, day, commit, digest)
        assigned = owner_assigned(existing, owner)
        if not changed and assigned:
            return existing["html_url"]
        if changed:
            expected_body = payload["body"]
            api(endpoint, method="PATCH", data={"body": expected_body})
        if not assigned:
            api(endpoint + "/assignees", data={"assignees": [owner]})

    confirmed = api(endpoint)
    if (confirmed["user"]["login"] != BOT or not owner_assigned(confirmed, owner)
            or marker not in (confirmed["body"] or "").splitlines()[:2]
            or (expected_body is not None and confirmed["body"] != expected_body)):
        raise RuntimeError(f"Could not verify the assigned delivery issue: {confirmed['html_url']}")
    return confirmed["html_url"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check-staged").add_argument("--date", required=True, type=date.fromisoformat)
    issue = sub.add_parser("issue")
    issue.add_argument("--date", required=True, type=date.fromisoformat)
    issue.add_argument("--repo", required=True)
    issue.add_argument("--commit", required=True)
    args = parser.parse_args()
    if args.command == "check-staged":
        raw = subprocess.check_output(["git", "diff", "--cached", "--raw", "--no-renames", "-z"])
        check_staged(args.date, raw)
    else:
        url = deliver(args.repo, args.date, args.commit)
        print(url)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
                print(f"Delivered the {args.date} edition in [this issue]({url}).", file=out)


if __name__ == "__main__":
    main()
