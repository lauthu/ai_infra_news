"""Search English digest records or retrieve one source with its evidence."""

import argparse
import json
from pathlib import Path
import re
import sqlite3
import sys

if __package__:
    from .public_text import search_fields
else:
    from public_text import search_fields


def search(items, query, limit):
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
            fields = search_fields(item)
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
            if "review" in item:
                review = item["review"]
                hit.update(reviewed_on=review["reviewed_on"], summary=review["summary"],
                           tags=review.get("tags", item["tags"]))
            results.append(hit)
        return results
    finally:
        connection.close()


def get(items, source_id, edition):
    matches = [item for item in items if item["id"] == source_id
               and (edition is None or item["edition"] == edition)]
    if not matches:
        raise ValueError("No matching source in this index.")
    item = max(matches, key=lambda item: (item["date"], item["edition"] == item["date"]))
    # Present the reviewed reading first without overwriting any original fields.
    return {"review": item["review"], **item} if "review" in item else item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, help="Read a downloaded Pages index.json.")
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("search", help="Rank records containing all search terms.")
    find.add_argument("terms", nargs="+")
    find.add_argument("--limit", type=int, default=10)
    show = commands.add_parser("get", help="Read the latest or a specific archived occurrence.")
    show.add_argument("id")
    show.add_argument("--edition", help="Edition slug from a search result.")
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
        if args.command == "search":
            result = search(index["items"], " ".join(args.terms), args.limit)
        else:
            result = get(index["items"], args.id, args.edition)
    except (OSError, ValueError, KeyError, sqlite3.Error) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
