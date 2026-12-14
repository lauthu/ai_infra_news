"""Append one technical review for an exact occurrence of a daily source."""

from datetime import date
import json
from pathlib import Path
import re

if __package__:
    from . import edition, local_edition, public_text, technical_evidence
else:
    import edition
    import local_edition
    import public_text
    import technical_evidence


def iso(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Expected a calendar date in YYYY-MM-DD form")
    return value


def review_path(root, day, key):
    if not re.fullmatch(r"[a-f0-9]{24}", key):
        raise ValueError("Expected a collector ID")
    path = root.resolve() / "reviews" / iso(day) / f"{key}.json"
    if any(p.is_symlink() for p in (path.parent.parent, path.parent, path)):
        raise ValueError("Symlinks are not allowed in the reviews directory")
    return path


def validated(original, day, data):
    if not isinstance(data, dict) or "reviewed_on" not in data or iso(data["reviewed_on"]) < day:
        raise ValueError("Review must be dated on or after the original edition")
    changes = data.get("changes")
    technical_evidence.check_text(changes)
    if not public_text.plain(changes):
        raise ValueError("Describe the changes in plain English")
    draft = {k: v for k, v in data.items() if k not in {"reviewed_on", "changes"}}
    evidence = local_edition.validate_draft({"url": original}, draft)
    del evidence["source_url"]
    return {"reviewed_on": data["reviewed_on"], "changes": changes, "headline": draft["headline"],
            "summary": draft["summary"], **evidence}


def binding(day, key, original):
    if technical_evidence.evidence_id(original) != key:
        raise ValueError("Review ID does not match the original URL")
    return {"edition": day, "source_id": key, "original_url": original}


def review_for(root: Path, edition: str, source_id: str, original_url: str) -> dict:
    path = review_path(root, edition, source_id)
    if not path.exists():
        return {}
    if not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_size > 65536:
        raise ValueError("Expected a regular review file of at most 64 KiB")
    record = json.loads(path.read_text(encoding="utf-8"))
    expected = binding(edition, source_id, original_url)
    if not isinstance(record, dict) or any(record.pop(k, None) != v for k, v in expected.items()):
        raise ValueError("Review must match this edition, collector ID and exact revision")
    return validated(original_url, edition, record)


def save(root: Path, day: str, source_id: str, original_url: str, reviewed_on: str, draft: dict) -> Path:
    """Write the review atomically and refuse to replace an earlier review."""
    path = review_path(root, day, source_id)
    if path.exists():
        raise ValueError("Already reviewed")
    if not isinstance(draft, dict) or "reviewed_on" in draft:
        raise ValueError("Expected a review draft without a date")
    record = binding(day, source_id, original_url)
    record.update(validated(original_url, day, dict(draft, reviewed_on=reviewed_on)))
    name = str(path.relative_to(root.resolve()))
    body = json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if len(body.encode("utf-8")) > 65536:
        raise ValueError("Review exceeds 64 KiB")
    edition.write_edition(root.resolve(), {name: body}, {}, date.fromisoformat(day), public=False)
    return path
