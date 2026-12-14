"""Select recently updated AI infrastructure items for a Shanghai calendar day."""

import argparse
import io
import json
import re
import sqlite3
import subprocess
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import NamedTuple, Optional
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from zoneinfo import ZoneInfo

if __package__:
    from . import collect, conferences
    from .source_card import metadata
else:
    import collect
    import conferences
    from source_card import metadata


SHANGHAI = ZoneInfo("Asia/Shanghai")
UTC = timezone.utc
MAX_ITEMS = 5
MAX_PER_SOURCE = 2


def timestamp(value):
    if not value:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp missing timezone: {value!r}")
    return parsed.astimezone(UTC)


class ArchivedRevision(NamedTuple):
    updated: Optional[datetime]
    version: int
    path: str

    @property
    def order(self):
        return self.version, self.updated or datetime.min.replace(tzinfo=UTC)


def paper_version(url):
    return collect.revision_number(collect.urls(url)[2]) if url else 0


def card_revision(content, path):
    fields = metadata(content)
    if fields.get("id") and "updated" in fields:
        return fields["id"], ArchivedRevision(timestamp(fields["updated"]), paper_version(fields.get("url")), path)
    return None


def archived_revisions(root, titles=None):
    """Use committed cards so an interrupted local draft cannot hide an item."""
    git = ["git", "-C", str(root)]
    head = subprocess.run(git + ["rev-parse", "--verify", "--quiet", "HEAD"],
                          stdout=subprocess.DEVNULL)
    if head.returncode == 1:
        return {}
    head.check_returncode()
    listing = subprocess.check_output(git + ["ls-tree", "-r", "-z", "HEAD", "--", "sources"])
    objects = []
    for entry in listing.split(b"\0"):
        info, _, name = entry.partition(b"\t")
        if name.endswith(b".md") and info.startswith(b"100"):
            objects.append((info.split()[2], name.decode("utf-8")))
    revisions = {}
    if objects:
        raw = subprocess.check_output(git + ["cat-file", "--batch"],
                                      input=b"\n".join(oid for oid, _ in objects) + b"\n")
        blobs = io.BytesIO(raw)
        for oid, path in objects:
            object_id, kind, size = blobs.readline().split()
            if kind != b"blob" or oid != object_id:
                raise ValueError("Unexpected source note object from git")
            content = blobs.read(int(size)).decode("utf-8")
            card = card_revision(content, path)
            if titles is not None:
                original = re.search(r"^Original title: (.+)$", content, re.M) or re.search(r"^# (.+)$", content, re.M)
                if original:
                    key = conferences.title_key(original[1])
                    titles.setdefault(key, set()).add(metadata(content).get("source"))
            blobs.read(1)  # git terminates each blob with a newline
            if card:
                item_id, revision = card
                previous = revisions.get(item_id)
                if previous is None or revision.order > previous.order:
                    revisions[item_id] = revision
    return revisions


def normalized_text(text):
    return " ".join(re.sub(r"[-_/‐‑–]+", " ", text.casefold()).split())


def topic_patterns(config):
    result = {}
    for topic, terms in config["topics"].items():
        patterns = []
        for term in terms:
            value = normalized_text(term)
            if not value:
                continue
            start = r"(?<![a-z0-9])" if value[0].isascii() and value[0].isalnum() else ""
            end = r"(?![a-z0-9])" if value[-1].isascii() and value[-1].isalnum() else ""
            patterns.append(re.compile(start + re.escape(value) + end))
        result[topic] = patterns
    return result


def url_key(url):
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid"}]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(),
                       parts.path or "/", urlencode(sorted(query)), ""))


def candidate(row, patterns, revisions, start, end):
    published = timestamp(row["published"])
    updated = timestamp(row["updated"])
    source = row["source"]
    dates = [v for v in (published, updated) if v is not None]
    if any(value > end for value in dates):
        return None
    # A user can share an older work today. Keep that signal distinct from its source revision.
    share_time = row["inbox_seen"] if "inbox_seen" in row.keys() else None
    if not share_time and source == "inbox":
        share_time = row["first_seen"]
    shared = timestamp(share_time)
    shared_by_cutoff = shared is not None and shared <= end
    if shared_by_cutoff:
        dates.append(shared)
    if not dates or max(dates) < start:
        return None
    latest = max(dates)

    last_archived = revisions.get(row["id"])
    if last_archived:
        # GitHub often edits a release description after the tag was announced.
        # The tag is already part of the collector ID, so that edit is not a new release.
        if source.endswith("-releases") and urlsplit(row["url"]).hostname == "github.com":
            return None
        # RSS announcement times can differ from submission times or coincide
        # across versions. A pinned paper's version survives a cold cache.
        if last_archived.version:
            if paper_version(row["url"]) <= last_archived.version:
                return None
        elif source == "inbox" or updated is None or (last_archived.updated and updated <= last_archived.updated):
            return None

    title = normalized_text(row["title"] or "")
    description = normalized_text(row["summary"] or "")
    source_terms = normalized_text(source)
    topics = []
    points = 0
    for topic, terms in patterns.items():
        title_hits = sum(bool(term.search(title)) for term in terms)
        body_hits = sum(bool(term.search(description)) for term in terms)
        source_hit = any(term.search(source_terms) for term in terms)
        if title_hits or body_hits or source_hit:
            topics.append(topic)
            points += 4 * min(title_hits, 2) + min(body_hits, 2) + int(source_hit)
    if shared_by_cutoff:
        points += 8
        if not topics:
            topics.append("Manual inbox")
    if not topics:
        return None

    hours_old = (end - latest).total_seconds() / 3600
    score = points + max(0, 3 - hours_old / 24)
    summary = " ".join((row["summary"] or "").split())
    result = {key: row[key] or "" for key in ("id", "title", "url", "source", "published", "updated")}
    if last_archived:
        result["previous_card"] = last_archived.path
    if shared_by_cutoff:
        result["inbox_seen"] = share_time
    result.update(summary=summary[:449] + "…" if len(summary) > 450 else summary, topics=topics)
    return score, latest, result


def select(root, day, now=None, *, ignore_existing=False, wechat_preview=False, accept_url=None):
    digest = f"digests/{day.isoformat()}.md"
    result = {"date": day.isoformat(), "status": "no_candidates", "digest": digest, "candidates": []}
    if not ignore_existing and not wechat_preview and (root / digest).is_file():
        result["status"] = "existing_digest"
        return result

    config = json.loads((root / "config" / "interests.json").read_text(encoding="utf-8"))
    window = int(config["lookback_days"])
    if window <= 0:
        raise ValueError("lookback_days must be positive")
    local_start = datetime.combine(day - timedelta(days=window - 1), time.min, SHANGHAI)
    local_end = datetime.combine(day, time.max, SHANGHAI)
    end = min(now or datetime.now(UTC), local_end.astimezone(UTC))
    start = local_start.astimezone(UTC)
    patterns = topic_patterns(config)
    enabled = None
    subscription_file = root / "config/feeds.json"
    if wechat_preview or subscription_file.exists():
        feeds = json.loads(subscription_file.read_text(encoding="utf-8"))
        enabled = {feed["id"] for feed in feeds if not wechat_preview or feed.get("type") == "wechat"}
        if not wechat_preview:
            enabled.add("inbox")
    # A translation preview can replay an already-published revision.
    titles = {}
    revisions = {} if wechat_preview else archived_revisions(root, titles)
    db_uri = (root / ".state" / "news.sqlite3").resolve().as_uri() + "?mode=ro"
    ranked = []
    with sqlite3.connect(db_uri, uri=True) as db:
        db.row_factory = sqlite3.Row
        for row in db.execute("SELECT * FROM items"):
            if enabled is not None and row["source"] not in enabled:
                # A shared URL may originally have come from a retired feed.
                shared = timestamp(row["inbox_seen"]) if "inbox_seen" in row.keys() else None
                if wechat_preview or shared is None or not start <= shared <= end:
                    continue
                row = dict(row, source="inbox")
            match = candidate(row, patterns, revisions, start, end)
            if match:
                ranked.append(match)
    ranked.sort(key=lambda entry: (-entry[0], -entry[1].timestamp(), entry[2]["id"]))

    seen_urls = set()
    counts = {}
    for _, _, item in ranked:
        key = url_key(item["url"])
        source = item["source"]
        if key in seen_urls or counts.get(source, 0) >= MAX_PER_SOURCE:
            continue
        if source == "arxiv" and "proceedings" in titles.get(conferences.title_key(item["title"]), set()):
            continue
        if accept_url and (conferences.paper_url(item["url"]) or not accept_url(item["url"])):
            result.setdefault("deferred_public", []).append(item["id"])
            continue
        result["candidates"].append(item)
        seen_urls.add(key)
        counts[source] = counts.get(source, 0) + 1
        if len(result["candidates"]) == MAX_ITEMS:
            break
    if not wechat_preview and len(result["candidates"]) < MAX_ITEMS:
        # A conference reading uses a free slot, never replaces current news.
        excluded = set(titles) | {conferences.title_key(i["title"]) for i in result["candidates"]}
        paper = conferences.pick(conferences.load(root), day, revisions, excluded)
        if paper and (not accept_url or accept_url(paper["url"])):
            result["candidates"].append(paper)
    if result["candidates"]:
        result["status"] = "ready"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=datetime.now(SHANGHAI).date(),
                        help="Shanghai calendar day (YYYY-MM-DD)")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--wechat-preview", action="store_true",
                        help="Re-rank the configured WeChat accounts for an editorial preview")
    args = parser.parse_args()
    try:
        result = select(args.root.resolve(), args.date, wechat_preview=args.wechat_preview)
    except (OSError, ValueError, sqlite3.Error, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"brief: {exc}\n")
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
