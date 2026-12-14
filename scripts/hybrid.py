"""Prepare and verify a local Codex edition, or catch up on earlier fallback articles."""

import argparse
from contextlib import redirect_stdout
from datetime import date, datetime, time
import json
from pathlib import Path
import subprocess
import sys

if __package__:
    from . import brief, build_pages, check, collect, local_edition, news_reviews, notify
else:
    import brief
    import build_pages
    import check
    import collect
    import local_edition
    import news_reviews
    import notify


START = date(2026, 12, 14)
HANDOFF = time(13, 50)
ORIGIN = "git@github.com:lauthu/ai_infra_news.git"


def now():
    return datetime.now(brief.SHANGHAI)


def queue(root, today, since=START):
    """Reconstruct outstanding work from the public archive, oldest edition first."""
    pending = []
    warnings = []
    for entry in reversed(build_pages.read_editions(root, report=warnings.append)):
        if entry.slug != entry.day.isoformat() or not since <= entry.day <= today:
            continue
        for item in entry.items:
            if item.method not in build_pages.FALLBACK_METHODS:
                continue
            key = build_pages.evidence_id(item.url)
            if not news_reviews.review_for(root, entry.slug, key, item.url):
                pending.append({"edition": entry.slug, "id": key, "title": item.title, "url": item.url,
                                "method": item.method, "card": item.card})
    if warnings:
        raise ValueError("\n".join(warnings))
    return pending


def apply_reviews(root, today):
    """Validate each available draft independently. A missing or rejected file stays queued."""
    files, rejected = [], {}
    for item in queue(root, today):
        name = f"reviews/{item['edition']}/{item['id']}.json"
        draft = root / ".state" / name
        if not draft.exists():
            continue
        try:
            data = json.loads(draft.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("headline") != item["title"]:
                raise ValueError("Use the exact archived title for a review")
            news_reviews.save(root, item["edition"], item["id"], item["url"], today.isoformat(), data)
            files.append(name)
        except (ValueError, OSError) as exc:
            rejected[name] = str(exc)
    return {"files": files, "rejected": rejected, "pending": queue(root, today)}


def before_handoff(day):
    stamp = now()
    if stamp.date() != day or stamp.time() >= HANDOFF:
        raise ValueError("The local window has closed. Leave today's edition to Actions.")


def prepare(root, day):
    if (root / "digests" / f"{day}.md").exists():
        return {"status": "existing_digest", "date": str(day)}
    before_handoff(day)
    if (root / ".state/news.sqlite3").exists() or any(
            p.name != "shared.md" or p.is_symlink() for p in (root / "inbox").glob("*.md")):
        raise ValueError("Prepare once in a fresh public clone without local candidates or inbox notes")
    with redirect_stdout(sys.stderr):
        if collect.run(root, day):
            raise ValueError("All feeds failed. Let Actions retry collection.")
    # Freeze the selection time so an entry published while editing cannot change the shortlist.
    stamp = now()
    plan = brief.select(root, day, stamp, accept_url=build_pages.original)
    plan["selected_at"] = stamp.isoformat()
    (root / ".state/selection.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    return plan


def publish(root, day, *, defer_paper=False):
    before_handoff(day)
    plan = json.loads((root / ".state/selection.json").read_text(encoding="utf-8"))
    stamp = datetime.fromisoformat(plan.pop("selected_at"))
    if (plan.get("status") != "ready" or stamp.astimezone(brief.SHANGHAI).date() != day or
            plan != brief.select(root, day, stamp, accept_url=build_pages.original)):
        raise ValueError("No matching shortlist for today")
    if defer_paper:
        plan["candidates"] = [item for item in plan["candidates"] if item["source"] != "proceedings"]
        if not plan["candidates"]:
            return {"status": "deferred", "files": []}
    drafts = {item["id"]: json.loads((root / ".state/drafts" / (item["id"] + ".json")).read_text(encoding="utf-8"))
              for item in plan["candidates"]}
    return local_edition.publish(root, day, plan["candidates"], drafts)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def check_checkout(root):
    if git(root, "remote", "get-url", "--push", "--all", "origin").decode().splitlines() != [ORIGIN]:
        raise ValueError("Unexpected public repository")
    if git(root, "status", "--porcelain") or git(root, "rev-parse", "HEAD") != git(root, "rev-parse", "origin/main"):
        raise ValueError("Use a clean main checkout with no unpublished commits")


def push(root, day, files, fresh):
    """Only stage generated files. A concurrent update must win over this checkout."""
    git(root, "add", "--", *files)
    staged = git(root, "diff", "--cached", "--name-only", "--no-renames", "-z")
    if set(staged.decode().split("\0")[:-1]) != set(files):
        raise ValueError("Unexpected staged paths")
    raw = git(root, "diff", "--cached", "--raw", "--no-renames", "-z")
    if fresh:
        notify.check_staged(day, raw)
        message = f"Publish the reviewed AI infrastructure edition for {day}"
    else:
        for meta in raw.split(b"\0")[:-1:2]:
            if not meta.startswith(b":000000 100644 ") or not meta.endswith(b" A"):
                raise ValueError("Only new regular review files are allowed")
        message = f"Add technical reviews of {len(files)} archived articles on {day}"
    git(root, "diff", "--cached", "--check")
    git(root, "commit", "-m", message)
    if fresh:
        before_handoff(day)
    git(root, "push", "origin", "HEAD:refs/heads/main")
    return git(root, "rev-parse", "HEAD").decode().strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("queue", "prepare", "publish", "review"))
    parser.add_argument("--push", action="store_true", help="Commit checked outputs in a fresh clone and push to main.")
    parser.add_argument("--defer-paper", action="store_true",
                        help="Keep an unreadable proceedings suggestion out of the otherwise complete edition.")
    args = parser.parse_args()
    if args.defer_paper and args.command != "publish":
        parser.error("--defer-paper only applies to publish")
    root = Path(__file__).resolve().parents[1]
    day = now().date()
    if args.command in ("prepare", "queue"):
        if args.push:
            parser.error("--push only applies to publish and review")
        result = prepare(root, day) if args.command == "prepare" else queue(root, day)
    else:
        if args.push:
            check_checkout(root)
        fresh = args.command == "publish"
        result = publish(root, day, defer_paper=args.defer_paper) if fresh else apply_reviews(root, day)
        if result["files"]:
            errors = list(check.check(root)) + check.public_archive_errors(root)
            if errors:
                raise ValueError("\n".join(errors))
            if args.push:
                result["commit"] = push(root, day, result["files"], fresh)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(isinstance(result, dict) and result.get("rejected")))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
