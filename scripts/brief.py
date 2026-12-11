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
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from zoneinfo import ZoneInfo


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


def card_revision(content):
    lines = content.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return None
    fields = {}
    for line in lines[1:lines.index("---", 1)]:
        key, sep, value = line.partition(":")
        if sep and key in {"id", "updated"}:
            value = value.strip()
            if value.startswith('"'):
                value = json.loads(value)
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1].replace("''", "'")
            fields[key] = value
    if fields.get("id") and "updated" in fields:
        return fields["id"], timestamp(fields["updated"])
    return None


def archived_revisions(root):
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
            objects.append(info.split()[2])
    revisions = {}
    if objects:
        raw = subprocess.check_output(git + ["cat-file", "--batch"],
                                      input=b"\n".join(objects) + b"\n")
        blobs = io.BytesIO(raw)
        for oid in objects:
            object_id, kind, size = blobs.readline().split()
            if kind != b"blob" or oid != object_id:
                raise ValueError("Unexpected source note object from git")
            card = card_revision(blobs.read(int(size)).decode("utf-8"))
            blobs.read(1)  # git terminates each blob with a newline
            if card:
                item_id, updated = card
                previous = revisions.get(item_id)
                if previous is None or (updated is not None and previous < updated):
                    revisions[item_id] = updated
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
    if row["id"] in revisions and (source == "inbox" or updated is None or
                                    (last_archived is not None and updated <= last_archived)):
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
    if shared_by_cutoff:
        result["inbox_seen"] = share_time
    result.update(summary=summary[:449] + "…" if len(summary) > 450 else summary, topics=topics)
    return score, latest, result


def select(root, day, now=None, *, ignore_existing=False, wechat_preview=False):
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
    accounts = None
    if wechat_preview:
        feeds = json.loads((root / "config/feeds.json").read_text(encoding="utf-8"))
        accounts = {feed["id"] for feed in feeds if feed.get("type") == "wechat"}
    # A translation preview can replay an already-published revision.
    revisions = {} if wechat_preview else archived_revisions(root)
    db_uri = (root / ".state" / "news.sqlite3").resolve().as_uri() + "?mode=ro"
    ranked = []
    with sqlite3.connect(db_uri, uri=True) as db:
        db.row_factory = sqlite3.Row
        for row in db.execute("SELECT * FROM items"):
            if accounts is not None and row["source"] not in accounts:
                continue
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
        result["candidates"].append(item)
        seen_urls.add(key)
        counts[source] = counts.get(source, 0) + 1
        if len(result["candidates"]) == MAX_ITEMS:
            break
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
