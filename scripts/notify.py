"""Validate the editorial changes and deliver a commit-pinned edition as a private issue."""

import argparse
from datetime import date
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
        regular = new_mode == "100644" and old_mode in (":000000", ":100644")
        if not regular or not ((name == digest or note) and status == "A" or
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


def issue_details(repo, owner, day, commit, digest):
    # YAML properties belong in the Git archive; the issue shows the readable edition.
    digest = re.sub(r"\A---\r?\n.*?\r?\n---(?:\r?\n|$)", "", digest, count=1, flags=re.S)
    text = LINK.sub(lambda m: "](" + archive_link(repo, commit, m[1].strip("<>"), day) + ")", digest).strip()
    marker = f"<!-- news-digest:{day} -->"
    url = archive_link(repo, commit, "", day)
    return marker, {
        "title": f"AI infrastructure digest · {day}",
        "assignees": [owner],
        "body": f"{marker}\n\n@{owner}, your [archived English edition]({url}) is ready.\n\n{text}\n",
    }


def api(endpoint, *, data=None, paginate=False, raw=False):
    command = ["gh", "api"]
    if paginate:
        command += ["--paginate", "--slurp"]
    if raw:
        command += ["-H", "Accept: application/vnd.github.raw+json"]
    if data is not None:
        command += ["--method", "POST", "--input", "-"]
    output = subprocess.check_output(command + [endpoint], text=True,
                                     input=json.dumps(data) if data is not None else None)
    return output if raw else json.loads(output)


def deliver(repo, day, commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("A full published Git commit is required")
    base = f"repos/{repo}"
    info = api(base)
    if not info["private"] or info["owner"]["type"] != "User":
        raise ValueError("Delivery requires a private personal repository")
    owner = info["owner"]["login"]
    # Read the published content before checking or creating a notification.
    digest = api(f"{base}/contents/digests/{day}.md?ref={commit}", raw=True)
    marker, payload = issue_details(repo, owner, day, commit, digest)
    pages = api(f"{base}/issues?state=all&creator=github-actions%5Bbot%5D&per_page=100", paginate=True)
    for page in pages:
        for issue in page:
            if ("pull_request" not in issue and issue["user"]["login"] == BOT and
                    (marker in (issue["body"] or "") or issue["title"] == payload["title"])):
                return issue["html_url"]
    created = api(base + "/issues", data=payload)
    confirmed = api(f"{base}/issues/{created['number']}")
    names = {a["login"].casefold() for a in confirmed["assignees"]}
    if confirmed["user"]["login"] != BOT or owner.casefold() not in names or marker not in confirmed["body"]:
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
                print(f"Delivered the {args.date} edition in [this private issue]({url}).", file=out)


if __name__ == "__main__":
    main()
