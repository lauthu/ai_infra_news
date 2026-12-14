"""Search English digest records, retrieve evidence, or browse conference titles."""

import argparse
import json
from pathlib import Path
import re
import sqlite3
import sys

if __package__:
    from .public_text import search_fields
    from .revisions import current_records, reading, reviewed
else:
    from public_text import search_fields
    from revisions import current_records, reading, reviewed


def search(items, query, limit, *, history=False):
    selected = current_records(items)
    if not history:
        items = list(selected.values())
    words = re.findall(r"[^\W_]+", query, re.UNICODE)
    if not words:
        raise ValueError("Enter at least one search term.")
    if limit < 1:
        raise ValueError("The result limit must be positive.")
    # unicode61 splits dates and decimal values on punctuation. Check their
    # literal form before ranking so unrelated numbers cannot fill the limit.
    literals = [re.compile(r"(?<!\d)" + re.escape(term) + r"(?!\d)", re.I)
                for term in re.findall(r"\d{4}-\d{2}-\d{2}|[A-Za-z]*\d+(?:\.\d+)+[A-Za-z0-9]*", query)]
    match = " AND ".join(f'"{word}"' for word in words)
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute(
            "CREATE VIRTUAL TABLE docs USING fts5("
            "title, tags, prose, evidence, archive, tokenize='porter unicode61')"
        )
        for i, item in enumerate(items, start=1):
            fields = search_fields(item, history=history)
            if literals:
                text = " ".join(fields)
                if not all(pattern.search(text) for pattern in literals):
                    continue
            connection.execute(
                "INSERT INTO docs(rowid, title, tags, prose, evidence, archive) VALUES(?, ?, ?, ?, ?, ?)",
                (i, *fields),
            )
        rows = connection.execute(
            "SELECT rowid FROM docs WHERE docs MATCH ? "
            "ORDER BY bm25(docs, 6, 4, 1, 2, 0.2), rowid LIMIT ?", (match, limit),
        )
        fields = ("id", "edition", "published_date", "title", "tags", "permalink")
        results = []
        for row, in rows:
            item = items[row - 1]
            hit = {k: item[k] for k in fields if k in item}
            hit["reviewed"] = reviewed(item)
            if history:
                hit["current"] = selected[item["id"]] is item
            if item.get("summary"):
                hit["summary"] = item["summary"]
            if item.get("source_type") == "conference":
                hit.update(source_type="conference", venue=item["venue"], venue_year=item["venue_year"])
            if item.get("source_type") == "study":
                hit.update(source_type="study", venue=item["venue"], venue_year=item["venue_year"],
                           coverage=item["coverage"], summary=item["problem"])
            if "review" in item:
                review = item["review"]
                hit.update(reviewed_on=review["reviewed_on"], summary=review["summary"],
                           tags=review.get("tags", item["tags"]))
            results.append(hit)
        return results
    finally:
        connection.close()


def get(items, source_id, edition=None):
    matches = [item for item in items if item["id"] == source_id
               and (edition is None or item["edition"] == edition)]
    if not matches:
        raise ValueError("No matching source in this index.")
    if edition is None:
        return reading(current_records(matches)[source_id])
    item = matches[0]
    # Present the reviewed reading first without overwriting any original fields.
    return {"review": item["review"], **item} if "review" in item else item


def papers(index, keywords="", *, venue=None, year=None, limit=10):
    """Filter discovery records separately from the evidence index."""
    if limit < 1:
        raise ValueError("The result limit must be positive.")
    catalog = index.get("sources", {}).get("conferences", {})
    if venue and venue.casefold() == "isc":
        venue = "ISC High Performance"
    terms = keywords.casefold().split()
    matches = []
    for paper in catalog.get("papers", []):
        if venue and venue.casefold() != paper["venue"].casefold():
            continue
        if year is not None and year != paper["year"]:
            continue
        text = " ".join((paper["title"], paper["venue"], str(paper["year"]), *paper["topics"])).casefold()
        if all(term in text for term in terms):
            matches.append(paper)
    matches.sort(key=lambda p: (-p["year"], p["venue"].casefold(), p["title"].casefold()))
    return matches[:limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, help="Read a downloaded Pages index.json.")
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("search", help="Rank records containing all search terms.")
    find.add_argument("terms", nargs="+")
    find.add_argument("--history", action="store_true", help="Include older editions and superseded draft text.")
    find.add_argument("--limit", type=int, default=10)
    show = commands.add_parser("get", help="Read the preferred review or a specific archived occurrence.")
    show.add_argument("id")
    show.add_argument("--edition", help="Edition slug from a search result.")
    lookup = commands.add_parser("papers", help="List conference titles and links, newest conference year first.")
    lookup.add_argument("keywords", nargs="*", help="Terms in the title, venue, year or topics.")
    lookup.add_argument("--venue", help="Exact venue name, case insensitive.")
    lookup.add_argument("--year", type=int, help="Conference year.")
    lookup.add_argument("--limit", type=int, default=10)
    study = commands.add_parser("study", help="Search reviewed conference notes, optionally by topic and evidence.")
    study.add_argument("keywords", nargs="*")
    study.add_argument("--topic", help="Primary or related topic, e.g. KV Cache.")
    study.add_argument("--coverage", choices=["paper", "slides", "abstract"])
    study.add_argument("--venue")
    study.add_argument("--year", type=int)
    study.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    try:
        if args.index:
            index = json.loads(args.index.read_text(encoding="utf-8"))
        else:
            if __package__:
                from .build_pages import public_index
            else:
                from build_pages import public_index
            index = public_index(Path(__file__).resolve().parents[1])
        if index.get("schema_version") != 1:
            raise ValueError("Expected a version 1 Pages index.")
        notes = index.get("study", {}).get("papers", [])
        if args.command == "search":
            result = search(index["items"] + notes, " ".join(args.terms), args.limit, history=args.history)
        elif args.command == "study":
            if args.limit < 1:
                raise ValueError("The result limit must be positive.")
            rows = [p for p in notes
                    if (not args.coverage or args.coverage == p["coverage"])
                    and (not args.venue or args.venue.casefold() == p["venue"].casefold())
                    and (not args.year or args.year == p["venue_year"])
                    and (not args.topic or args.topic.casefold() in [t.casefold() for t in p["tags"]])]
            result = search(rows, " ".join(args.keywords), args.limit) if args.keywords else rows[:args.limit]
        elif args.command == "papers":
            result = papers(index, " ".join(args.keywords), venue=args.venue, year=args.year, limit=args.limit)
        else:
            result = get(index["items"] + notes, args.id, args.edition)
    except (OSError, ValueError, KeyError, sqlite3.Error) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
