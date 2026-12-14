"""Read the public archive. Network requests never include the search terms."""
from datetime import datetime, timezone
from http.client import HTTPException
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from time import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SITE = "https://lauthu.github.io/ai_infra_news/"
URL = SITE + "index.json"
TTL = 3600
MAX_BYTES = 64 * 1024 * 1024


def validate(data):
    """Reject incompatible or incomplete snapshots before replacing the last good one."""
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Expected an AI Infra News v1 index")
    current = data["current"]
    rows = data["items"] + data.get("study", {}).get("papers", [])
    keys = {}
    for row in rows:
        key = row["id"], row["edition"]
        if (key in keys or not row["title"] or not row["original_url"] or not row["permalink"]
                or not isinstance(row.get("tags"), list) or not row.get("date")):
            raise ValueError("Invalid or duplicate archive entry")
        keys[key] = row
    if not current or set(current) != {key[0] for key in keys}:
        raise ValueError("Incomplete current index")
    for source_id, ref in current.items():
        row = keys[source_id, ref["edition"]]
        if (ref["permalink"] != row["permalink"] or not isinstance(ref["reviewed"], bool)
                or ref["reading"] != ("review" if "review" in row else "record")):
            raise ValueError("Inconsistent current record")
        if row.get("source_type") == "study":
            if not all(row.get(k) for k in ("problem", "mechanism", "result", "limits", "coverage", "evidence_url")):
                raise ValueError("Incomplete study note")
        elif not row.get("review", row).get("summary"):
            raise ValueError("Missing digest summary")
    return data


def cache_file():
    base = Path(os.getenv("XDG_CACHE_HOME") or Path.home() / ".cache")
    return Path(os.getenv("AI_INFRA_NEWS_CACHE") or base / "ai-infra-news") / "snapshot-v1.json"


def save(path, snapshot):
    path.parent.mkdir(parents=True, exist_ok=True)
    fp = NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False)
    try:
        with fp:
            json.dump(snapshot, fp, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        os.replace(fp.name, path)
    finally:
        Path(fp.name).unlink(missing_ok=True)


def fetch(previous):
    headers = {"Accept": "application/json", "User-Agent": "ai-infra-news-skill/1"}
    if previous and previous.get("etag"):
        headers["If-None-Match"] = previous["etag"]
    try:
        response = urlopen(Request(URL, headers=headers), timeout=12)
    except HTTPError as exc:
        exc.close()
        if exc.code == 304 and "If-None-Match" in headers:
            return dict(previous, checked=time()), "unchanged"
        raise
    with response:
        if response.status != 200 or response.geturl() != URL:
            raise ValueError("Unexpected index response")
        content = response.read(MAX_BYTES + 1)
        if len(content) > MAX_BYTES:
            raise ValueError("Index exceeds the 64 MiB download limit")
        data = validate(json.loads(content))
        return {"index": data, "checked": time(), "etag": response.headers.get("ETag")}, "downloaded"


def load(args):
    """Keep the ETag and its exact data in a single atomic file."""
    if args.index:
        return validate(json.loads(args.index.read_bytes())), {"state": "local"}
    path = cache_file()
    previous = None
    try:
        cached = json.loads(path.read_bytes())
        validate(cached["index"])
        age = time() - cached["checked"]
        datetime.fromtimestamp(cached["checked"], timezone.utc)
        previous = cached
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
        pass
    if args.offline:
        if not previous:
            raise ValueError("No valid local cache. Run sync online or supply --index FILE.")
        state = "offline"
    elif previous and args.command != "sync" and 0 <= age < TTL:
        state = "cached"
    else:
        try:
            updated, state = fetch(previous)
            save(path, updated)
            previous = updated
        except (OSError, HTTPException, ValueError, KeyError, TypeError, AttributeError) as exc:
            if not previous or args.command == "sync":
                raise ValueError(f"Could not synchronize {URL} ({exc}). Try --index FILE.") from exc
            print(f"Refresh failed ({exc}). Using the last valid snapshot.", file=sys.stderr)
            state = "stale"
    checked = datetime.fromtimestamp(previous["checked"], timezone.utc).isoformat(timespec="seconds")
    return previous["index"], {"state": state, "checked_at": checked}
