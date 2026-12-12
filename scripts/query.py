"""Search English digest records or retrieve one source with its evidence."""

import argparse
import json
from pathlib import Path
import re
import sqlite3
import sys


def search(items, query, limit):
    words = re.findall(r"[^\W_]+", query, re.UNICODE)
    if not words:
        raise ValueError("Enter at least one search term.")
    if limit < 1:
        raise ValueError("The result limit must be positive.")
    match = " AND ".join(f'"{word}"' for word in words)
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute(
            "CREATE VIRTUAL TABLE docs USING fts5("
            "title, tags, prose, evidence, tokenize='porter unicode61')"
        )
        for i, item in enumerate(items, start=1):
            evidence = []
            for field in ("outline", "formulas", "metrics", "figures"):
                for entry in item.get(field, []):
                    evidence.extend(str(v) for k, v in entry.items() if k != "source_url")
            for table in item.get("result_tables", []):
                evidence.extend([table["label"], *table["columns"]])
                for row in table["rows"]:
                    evidence.extend(row)
            connection.execute(
                "INSERT INTO docs(rowid, title, tags, prose, evidence) VALUES(?, ?, ?, ?, ?)",
                (i, item["title"], " ".join(item["tags"]),
                 " ".join(item.get(k) or "" for k in ("publisher", "account_name", "source_id", "source_type",
                                                       "summary", "analysis", "editorial_context",
                                                       "published_date", "edition")),
                 " ".join(evidence)),
            )
        rows = connection.execute(
            "SELECT rowid FROM docs WHERE docs MATCH ? "
            "ORDER BY bm25(docs, 6, 4, 1, 2), rowid LIMIT ?", (match, limit),
        )
        fields = ("id", "edition", "published_date", "title", "tags", "permalink")
        return [{k: items[row - 1][k] for k in fields if k in items[row - 1]} for row, in rows]
    finally:
        connection.close()


def get(items, source_id, edition):
    matches = [item for item in items if item["id"] == source_id
               and (edition is None or item["edition"] == edition)]
    if not matches:
        raise ValueError("No matching source in this index.")
    return max(matches, key=lambda item: (item["date"], item["edition"] == item["date"]))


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
