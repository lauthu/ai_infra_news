"""Collect public RSS/Atom entries and local inbox links into the news database."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import sqlite3
import sys
from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo


SHANGHAI = ZoneInfo("Asia/Shanghai")
MAX_FEED_BYTES = 16 * 1024 * 1024
ARXIV_ID = re.compile(r"^/(?:abs|html|pdf)/((?:[a-z.-]+/)?[0-9.]+)(v\d+)?(?:\.pdf)?$", re.I)
MD_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")
PLAIN_URL = re.compile(r"^(https?://\S+)(?:\s+(.*))?$")


def utc(value):
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def timestamp(text):
    if not text:
        return ""
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = parsedate_to_datetime(text)
        except (TypeError, ValueError, OverflowError):
            return ""
    return utc(parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed)


def plain_text(value, limit):
    value = re.sub(r"<(script|style)\b[^>]*>.*?</\1\s*>", " ", value, flags=re.I | re.S)
    value = re.sub(r"<[^>]+>", " ", value)
    text = " ".join(unescape(value).split())
    return text[:limit].strip()


def urls(value, revision_hint=""):
    """Return an article identity, a usable source link and the arXiv revision."""
    parts = urlsplit(value.strip())
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username or parts.password:
        raise ValueError("source requires a public HTTP(S) article URL")
    host = parts.hostname.lower()
    arxiv = ARXIV_ID.fullmatch(parts.path) if host in ("arxiv.org", "www.arxiv.org", "export.arxiv.org") else None
    if arxiv:
        base = "https://arxiv.org/abs/" + arxiv[1]
        match = re.search(re.escape(arxiv[1]) + r"(v\d+)\b", revision_hint, re.I)
        version = arxiv[2] or (match[1] if match else "")
        return base, base + version, version
    args = []
    for key, val in parse_qsl(parts.query, keep_blank_values=True):
        if key.startswith("utm_") or key in ("fbclid", "gclid"):
            continue
        if host == "mp.weixin.qq.com" and key not in ("__biz", "mid", "idx", "sn"):
            continue
        args.append((key, val))
    query = urlencode(args)
    origin = parts.netloc.lower()
    link = urlunsplit((parts.scheme, origin, parts.path, query, ""))
    key = urlunsplit((parts.scheme, origin, parts.path.rstrip("/"), urlencode(sorted(args)), ""))
    return key, link, ""


def item(source, title, link, summary, published, updated, hint=""):
    identity, url, revision = urls(link, hint)
    return {
        "id": hashlib.sha256(identity.encode()).hexdigest()[:24],
        "url": url, "source": source, "title": plain_text(title, 500) or url,
        "summary": plain_text(summary, 800), "published": published,
        "updated": updated or published, "revision": revision,
    }


def field(element, name):
    child = element.find("{*}" + name)
    return "".join(child.itertext()).strip() if child is not None else ""


def parse_feed(xml, source, base_url):
    root = ET.fromstring(xml)
    if root.tag == "rss" and root.find("channel") is not None:
        entries = root.findall("channel/item")
    elif root.tag == "{http://www.w3.org/2005/Atom}feed":
        entries = root.findall("{*}entry")
    else:
        raise ValueError("response is not RSS 2.0 or Atom")
    result = []
    for entry in entries:
        link = field(entry, "link")
        if not link:
            link = next((e.get("href", "") for e in entry.findall("{*}link")
                         if e.get("rel", "alternate") == "alternate"), "")
        if not link:
            continue
        summary = field(entry, "summary") or field(entry, "description") or field(entry, "content")
        published = timestamp(field(entry, "published") or field(entry, "pubDate"))
        updated = timestamp(field(entry, "updated") or field(entry, "date"))
        if source == "meituan" and not published:
            match = re.match(r"https?://tech\.meituan\.com/(\d{4})/(\d{2})/(\d{2})/", link)
            if match:
                published = timestamp("-".join(match.groups()) + "T00:00:00+08:00")
        try:
            result.append(item(source, field(entry, "title"), urljoin(base_url, link),
                               summary, published or updated, updated, field(entry, "guid") + " " + summary[:110]))
        except ValueError:
            continue
    if entries and not result:
        raise ValueError("no entries contained a usable article link")
    return result


def database(root):
    folder = root / ".state"
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(folder / "news.sqlite3", timeout=30)
    db.row_factory = sqlite3.Row
    with db:
        db.executescript("""
            BEGIN IMMEDIATE;
            CREATE TABLE IF NOT EXISTS items (
              id TEXT PRIMARY KEY, title TEXT, url TEXT, source TEXT, published TEXT, summary TEXT,
              updated TEXT, revision TEXT, first_seen TEXT, last_seen TEXT, in_inbox INTEGER DEFAULT 0,
              inbox_seen TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS feed_state (
              source TEXT PRIMARY KEY, url TEXT, etag TEXT, modified TEXT, last_attempt TEXT,
              last_success TEXT, error TEXT
            );
        """)
        columns = {row["name"] for row in db.execute("PRAGMA table_info(items)")}
        if "inbox_seen" not in columns:
            db.execute("ALTER TABLE items ADD COLUMN inbox_seen TEXT NOT NULL DEFAULT ''")
            # Older mixed-origin entries have no recoverable date for their first manual share.
            db.execute("UPDATE items SET inbox_seen=first_seen WHERE source='inbox' AND first_seen IS NOT NULL")
    return db


def save(db, entry, seen):
    prior = db.execute("SELECT * FROM items WHERE id=?", (entry["id"],)).fetchone()
    is_inbox = entry["source"] == "inbox"
    submitted = seen if is_inbox else ""
    if is_inbox:
        # There is no upstream time for a hand-submitted URL. Keep its first local timestamp.
        entry["updated"] = prior["first_seen"] if prior else seen
    if prior:
        db.execute("""
            UPDATE items SET last_seen=?, in_inbox=MAX(in_inbox, ?),
              inbox_seen=CASE WHEN inbox_seen='' THEN ? ELSE inbox_seen END WHERE id=?
        """, (seen, int(is_inbox), submitted, entry["id"]))
        if (is_inbox and prior["source"] != "inbox") or (not is_inbox and prior["source"] not in (entry["source"], "inbox")):
            return
        if prior["source"] == entry["source"]:
            if is_inbox:
                if entry["title"] == entry["url"] and prior["title"]:
                    entry["title"] = prior["title"]
                entry["summary"] = entry["summary"] or prior["summary"]
            if prior["revision"] and int((entry["revision"] or "v0")[1:]) < int(prior["revision"][1:]):
                return
            if entry["revision"] == prior["revision"] and prior["updated"] > entry["updated"]:
                return
            if entry["revision"] and prior["revision"] != entry["revision"] and entry["updated"] <= prior["updated"]:
                # RSS can stamp two arXiv revisions with the same announcement day.
                entry["updated"] = seen
            if prior["revision"] and prior["revision"] == entry["revision"]:
                entry["updated"] = prior["updated"]
            entry["published"] = prior["published"] or entry["published"]
    db.execute("""
        INSERT INTO items (id,title,url,source,published,summary,updated,revision,first_seen,last_seen,in_inbox,inbox_seen)
        VALUES (:id,:title,:url,:source,:published,:summary,:updated,:revision,:seen,:seen,:manual,:submitted)
        ON CONFLICT(id) DO UPDATE SET title=excluded.title,url=excluded.url,source=excluded.source,
          published=excluded.published,summary=excluded.summary,updated=excluded.updated,revision=excluded.revision
    """, dict(entry, seen=seen, manual=int(is_inbox), submitted=submitted))


def fetch(feed, cached):
    headers = {"User-Agent": "news/1.0 (personal AI infra feed reader)", "Accept": "application/atom+xml, application/rss+xml, application/xml"}
    if cached and cached["url"] == feed["url"]:
        if cached["etag"]:
            headers["If-None-Match"] = cached["etag"]
        if cached["modified"]:
            headers["If-Modified-Since"] = cached["modified"]
    try:
        with urlopen(Request(feed["url"], headers=headers), timeout=25) as resp:
            data = resp.read(MAX_FEED_BYTES + 1)
            if len(data) > MAX_FEED_BYTES:
                raise ValueError("feed exceeds size limit")
            return parse_feed(data, feed["id"], resp.url), resp.headers.get("ETag"), resp.headers.get("Last-Modified")
    except HTTPError as exc:
        if exc.code == 304 and cached:
            return [], cached["etag"], cached["modified"]
        raise


def read_inbox(root):
    for path in sorted((root / "inbox").glob("*.md")):
        if path.stem.lower() in ("readme", "template") or path.name.startswith((".", "_")):
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = re.sub(r"^[-*]\s+", "", line.strip())
            matches = list(MD_LINK.finditer(line))
            links = [(m[1], m[2], line[m.end():].strip()) for m in matches]
            if not links and (raw := PLAIN_URL.fullmatch(line)):
                links.append((raw[1], raw[1], raw[2] or ""))
            for title, link, note in links:
                try:
                    yield item("inbox", title, link, note, "", "")
                except ValueError:
                    continue


def run(root, day):
    seen = utc(datetime.now(timezone.utc))
    feeds = json.loads((root / "config/feeds.json").read_text(encoding="utf-8"))
    db = database(root)
    failures = 0
    try:
        cache = {r["source"]: dict(r) for r in db.execute("SELECT * FROM feed_state")}
        with ThreadPoolExecutor(max_workers=4) as executor:
            jobs = [(f, executor.submit(fetch, f, cache.get(f["id"]))) for f in feeds]
            for feed, job in jobs:
                sid = feed["id"]
                try:
                    entries, etag, modified = job.result()
                except Exception as exc:
                    failures += 1
                    with db:
                        db.execute("""
                            INSERT INTO feed_state(source,url,last_attempt,error) VALUES(?,?,?,?)
                            ON CONFLICT(source) DO UPDATE SET last_attempt=excluded.last_attempt,error=excluded.error
                        """, (sid, feed["url"], seen, str(exc)[:350]))
                    print(f"{sid}: {exc}", file=sys.stderr)
                    continue
                with db:
                    db.execute("BEGIN IMMEDIATE")
                    for entry in entries:
                        save(db, entry, seen)
                    db.execute("""
                        INSERT OR REPLACE INTO feed_state(source,url,etag,modified,last_attempt,last_success,error)
                        VALUES(?,?,?,?,?,?,NULL)
                    """, (sid, feed["url"], etag, modified, seen, seen))
                print(f"{sid}: {len(entries)}")
        with db:
            db.execute("BEGIN IMMEDIATE")
            count = 0
            for entry in read_inbox(root):
                save(db, entry, seen)
                count += 1
        print(f"inbox: {count}; day={day} Asia/Shanghai; feed_failures={failures}/{len(feeds)}")
        return 1 if feeds and failures == len(feeds) else 0
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--date", type=date.fromisoformat, default=datetime.now(SHANGHAI).date(),
                        help="Digest date (Asia/Shanghai), fetch always reads live feeds.")
    args = parser.parse_args()
    sys.exit(run(args.root, args.date))
