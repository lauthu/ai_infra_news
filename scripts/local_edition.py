"""Archive a complete, source-reviewed Codex shortlist without another model or network call."""

from datetime import date
from pathlib import Path
import re

if __package__:
    from . import brief, build_pages, edition, public_text, technical_evidence
else:
    import brief
    import build_pages
    import edition
    import public_text
    import technical_evidence


REQUIRED = {"headline", "summary", "analysis", "analysis_url", "outline"}
OPTIONAL = {"figures", "formulas", "metrics", "tags", "result_tables"}


def validate_draft(item: dict, draft: dict) -> dict:
    """Bind an English draft to its original source and return the validated evidence."""
    if not isinstance(draft, dict) or not REQUIRED <= draft.keys() <= REQUIRED | OPTIONAL:
        raise ValueError("Expected headline, summary, analysis, analysis_url, outline and optional evidence")
    original = item["url"]
    if not build_pages.original(original) or not draft["outline"]:
        raise ValueError("Expected an approved original and a nonempty technical outline")
    evidence = {"source_url": original, **{k: v for k, v in draft.items() if k not in {"headline", "summary"}}}
    # Strict structured output represents an absent comparison as null. A missing
    # baseline in the archive must stay distinct from a measured zero.
    if isinstance(evidence.get("metrics"), list):
        evidence["metrics"] = [
            {k: v for k, v in row.items() if k != "baseline_value" or v is not None}
            if isinstance(row, dict) else row for row in evidence["metrics"]
        ]
    technical_evidence.validate(evidence)
    for field in ("headline", "summary", "analysis"):
        if not isinstance(draft[field], str) or not public_text.plain(draft[field]):
            raise ValueError(f"Expected plain English {field}")

    citations = [draft["analysis_url"]]
    fields = list(evidence.get("tags", []))
    for group in technical_evidence.GROUPS:
        for row in evidence.get(group, []):
            citations.append(row["source_url"])
            for key, value in row.items():
                if key in {"source_url", "value", "baseline_value"}:
                    continue
                if key in {"expression", "latex"}:
                    # Inspect prose around TeX commands without rewriting the source notation.
                    value = re.sub(r"\\[a-zA-Z]+|\\[{}%,;!_ ]|[\[\]]", " ", value)
                fields.append(value)
    for table in evidence.get("result_tables", []):
        citations.append(table["source_url"])
        fields.extend([table["label"], *table["columns"]])
        for row in table["rows"]:
            fields.extend(row)
    if not all(build_pages.related_citation(url, original) for url in citations):
        raise ValueError("All evidence must cite the same source and revision")
    # Some measurements and table cells contain only a number or a symbol such as % or ×.
    if any(not public_text.plain("field " + field) for field in fields):
        raise ValueError("Expected plain English evidence, with links only in citation fields")
    return evidence


def publish(root: Path, day: date, items: list[dict], drafts: dict) -> dict:
    """Archive every selected item or none. Return the exact files for the staging check."""
    root = root.resolve()
    digest = f"digests/{day}.md"
    if edition.destination(root, digest).exists():
        raise ValueError(f"Already published: {digest}")
    if not isinstance(drafts, dict) or not 1 <= len(items) <= brief.MAX_ITEMS:
        raise ValueError("Expected a nonempty daily shortlist and drafts keyed by collector ID")
    ids = {item["id"] for item in items}
    if len(ids) != len(items) or ids != drafts.keys():
        raise ValueError("Expected exactly one review per selected source ID")
    reviewed = {}
    for item in items:
        key = item["id"]
        if technical_evidence.evidence_id(item["url"]) != key:
            raise ValueError(f"Collector ID does not match the source URL: {key}")
        draft = drafts[key]
        evidence = validate_draft(item, draft)
        editing = dict(evidence, headline=draft["headline"], summary=draft["summary"], why=draft["analysis"],
                       mode="editorial review", quote="", deep=True, reviewed_evidence=evidence)
        reviewed[key] = "Reviewed original article", editing
    report = {"status": "ready", "digest": digest, "candidates": items}
    return edition.archive_selected(root, day, report, public=True, reviewed=reviewed)
