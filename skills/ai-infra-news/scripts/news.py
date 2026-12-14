"""Search AI Infra News locally and retrieve evidence for selected sources."""
import argparse
import json
from pathlib import Path
import re
import sqlite3
import sys

from snapshot import SITE, load


def selected(row, ref):
    """The publisher resolves revisions. Never merge draft evidence into a review."""
    if ref["reading"] == "review":
        identity = ("id", "edition", "date", "title", "publisher", "original_url", "permalink",
                    "source_type", "source_card_url", "published_date", "venue", "venue_year", "tags")
        row = {**{k: row[k] for k in identity if k in row}, **row["review"]}
    return {**row, "reviewed": ref["reviewed"], "link": SITE + row["permalink"]}


def text_values(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key != "source_url":
                yield from text_values(item)
    elif isinstance(value, list):
        for item in value:
            yield from text_values(item)
    elif value is not None:
        yield str(value)


def fields(row):
    info = ("id", "edition", "original_url", "version", "publisher", "venue", "venue_year",
            "source_id", "account_name", "published_date", "reviewed_on", "coverage")
    prose = ("summary", "analysis", "editorial_context", "outline", "problem", "mechanism", "limits", "check")
    evidence = ("metrics", "figures", "formulas", "result_tables", "result")

    def flatten(keys):
        return " ".join(text_values([row.get(k) for k in keys]))

    source = flatten(info)
    paper = re.match(r"https://arxiv\.org/(?:html|abs)/(\d{4}\.\d{4,5})v\d+\b", row["original_url"])
    if paper:
        source += " " + paper[1]
    return row["title"], " ".join(row.get("tags", [])), source, flatten(prose), flatten(evidence)


def rank(rows, terms, limit):
    if not terms:
        return rows[:limit]
    query = " ".join(terms)
    words = re.findall(r"[^\W_]+", query)
    if not words:
        raise ValueError("Enter at least one search term")
    # Keep decimals, dates and paper versions intact despite FTS punctuation splitting.
    exact = [re.compile(r"(?<!\d)" + re.escape(t) + r"(?!\d)", re.I)
             for t in re.findall(r"\d{4}-\d{2}-\d{2}|[A-Za-z]*\d+(?:\.\d+)+[A-Za-z0-9]*", query)]
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE VIRTUAL TABLE docs USING fts5(title,tags,source,prose,evidence,tokenize='porter unicode61')")
        for i, row in enumerate(rows, 1):
            entry = fields(row)
            if exact and not all(pattern.search(" ".join(entry)) for pattern in exact):
                continue
            db.execute("INSERT INTO docs(rowid,title,tags,source,prose,evidence) VALUES(?,?,?,?,?,?)", (i, *entry))
        match = " AND ".join(f'"{w}"' for w in words)
        hits = db.execute("SELECT rowid FROM docs WHERE docs MATCH ? "
                          "ORDER BY bm25(docs,6,4,2,1,2),rowid LIMIT ?", (match, limit))
        return [rows[i - 1] for i, in hits]
    finally:
        db.close()


def brief(row):
    keys = ("id", "title", "edition", "reviewed", "publisher", "venue", "venue_year", "coverage", "link")
    result = {k: row[k] for k in keys if k in row}
    text = row.get("problem") or row["summary"]
    result["preview"] = text if len(text) <= 240 else text[:237] + "..."
    return result


def query(index, args):
    by_id = index["current"]
    notes = index.get("study", {}).get("papers", [])
    rows = index["items"] + notes
    if args.command in ("sync", "status"):
        days = [r["date"] for r in index["items"] if r["edition"] == r["date"]]
        return {"sources": len(by_id), "reviewed": sum(p["reviewed"] for p in by_id.values()),
                "study_notes": len(notes), "latest_daily": max(days, default=None), "url": SITE + "index.json"}
    if args.command in ("get", "history"):
        ref = by_id.get(args.id)
        if not ref:
            raise ValueError("Unknown source ID")
        versions = [r for r in rows if r["id"] == args.id]
        if args.command == "history":
            return [{"edition": r["edition"], "current": r["edition"] == ref["edition"],
                     "source": r["original_url"], "link": SITE + r["permalink"],
                     "supplementary_review": "review" in r} for r in versions]
        for row in versions:
            if row["edition"] == (args.edition or ref["edition"]):
                if args.edition:
                    return {**row, "link": SITE + row["permalink"]}
                return selected(row, ref)
        raise ValueError("No such edition for this source")
    if args.limit < 1:
        raise ValueError("Use a positive limit")
    candidates = []
    for row in rows:
        ref = by_id[row["id"]]
        if row["edition"] != ref["edition"]:
            continue
        if args.command == "study" and row.get("source_type") != "study":
            continue
        if args.reviewed_only and not ref["reviewed"]:
            continue
        if args.venue and args.venue.casefold() != row.get("venue", "").casefold():
            continue
        if args.year and args.year != row.get("venue_year"):
            continue
        if args.coverage and args.coverage != row.get("coverage"):
            continue
        record = selected(row, ref)
        if args.topic and args.topic.casefold() not in [t.casefold() for t in record.get("tags", [])]:
            continue
        candidates.append(record)
    return [brief(hit) for hit in rank(candidates, args.terms, args.limit)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--index", type=Path, help="Use a local Pages index.json without contacting the site.")
    source.add_argument("--offline", action="store_true", help="Read the cache without refreshing.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("sync", help="Check the public snapshot now, even if the cache is fresh.")
    commands.add_parser("status", help="Show coverage and cache freshness.")
    for name in ("search", "study"):
        command = commands.add_parser(name, help="Search preferred readings." if name == "search"
                                      else "Limit results to preferred conference notes.")
        command.add_argument("terms", nargs="+" if name == "search" else "*")
        command.add_argument("--topic", help="Exact primary or related topic.")
        command.add_argument("--venue")
        command.add_argument("--year", type=int)
        command.add_argument("--coverage", choices=["paper", "slides", "abstract"])
        command.add_argument("--reviewed-only", action="store_true")
        command.add_argument("--limit", type=int, default=5)
    get = commands.add_parser("get", help="Get the current reading, or an exact archived occurrence.")
    get.add_argument("id")
    get.add_argument("--edition", help="Include the original fields and any attached review.")
    commands.add_parser("history", help="List available editions of a source.").add_argument("id")
    args = parser.parse_args()
    if args.command == "sync" and (args.offline or args.index):
        parser.error("sync requires network access")
    try:
        index, meta = load(args)
        result = query(index, args)
        json.dump({"snapshot": meta, "result": result}, sys.stdout, ensure_ascii=False, indent=2)
        print()
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error) as exc:
        parser.exit(1, f"ai-infra-news: {exc}\n")


if __name__ == "__main__":
    main()
