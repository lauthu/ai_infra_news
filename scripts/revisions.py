"""Select a reading for each collector ID without rewriting archived evidence."""

import re


def reviewed(item):
    return bool(item.get("review") or item.get("editorial_review")
                or item.get("source_type") == "study" or item["edition"].endswith("-retrospective"))


def priority(item):
    # A later backfill or correction to v1 cannot supersede a reviewed v2.
    match = re.fullmatch(r"https://arxiv\.org/(?:abs|html)/\d{4}\.\d{4,5}v(\d+)/?(?:#.*)?", item.get("original_url", ""))
    return (reviewed(item), int(match[1]) if match else 0, item["date"],
            item["edition"] == item["date"], not item["edition"].endswith("-first"), item["edition"])


def current_records(items):
    """Choose before matching search terms, so old terms cannot resurrect old results."""
    selected = {}
    for item in items:
        key = item["id"]
        if key not in selected or priority(item) > priority(selected[key]):
            selected[key] = item
    return selected


def reading(item):
    """Expose one coherent set of claims and citations for a default get."""
    if "review" not in item:
        return {**item, "reviewed": reviewed(item)}
    # Whitelist attribution. A missing reviewed metric must never inherit a draft value.
    keys = ("id", "title", "date", "edition", "publisher", "original_url", "permalink",
            "source_type", "venue", "venue_year", "source_card_url", "source_id",
            "account_name", "published_date", "appearances", "tags")
    return {**{k: item[k] for k in keys if k in item}, **item["review"], "reviewed": True}
