"""Build a title-only paper catalog from DBLP and public conference programs."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen

if __package__:
    from . import brief, conferences, venue_sites
else:
    import brief
    import conferences
    import venue_sites


def proceedings(row):
    """Use exact proceedings keys. DBLP mdate is a metadata edit, never a publication date."""
    stream = row["key"].rsplit("/", 1)[0]
    year = int(row["year"])
    issue = row.get("number", "")
    if stream == "journals/pacmpl" and issue == "PLDI":
        return "PLDI", year
    if stream == "journals/pacmmod" and issue in ("1", "3", "4", "6"):
        # PACMMOD 3(4,6) and 4(1,3) are SIGMOD 2026. Issues 2 and 5 are PODS.
        return "SIGMOD", 2022 + int(row["volume"]) + int(issue in ("4", "6"))
    if stream == "journals/pvldb":
        return "VLDB", 2007 + int(row["volume"])
    conf = stream.removeprefix("conf/")
    if conf not in conferences.STREAMS:
        return None
    crossref = re.escape(f"{stream}/{year}") + (r"(?:-[1-9]\d*)?" if conf == "asplos" else "")
    if re.fullmatch(crossref, row.get("crossref", "")):
        return conferences.STREAMS[conf], year
    return None


def dblp_papers(rows):
    for row in rows:
        venue = proceedings(row)
        if not venue:
            continue
        name, year = venue
        for link in row.get("links", []):
            url = re.sub(r"^http://", "https://", link)
            if conferences.paper_url(url, name, year):
                yield {"venue": name, "year": year, "title": row["title"].removesuffix("."), "url": url}
                break


def program(site):
    venue, year, url = site
    try:
        req = Request(url, headers={"User-Agent": "ai-infra-news (https://github.com/lauthu/ai_infra_news)"})
        with urlopen(req, timeout=24) as response:
            if response.url.rstrip("/") != url.rstrip("/"):
                raise ValueError("Program URL changed")
            data = response.read(5_000_001)
        if len(data) > 5_000_000:
            raise ValueError("Unexpected program size")
        papers = venue_sites.parse(venue, year, data)
        print(f"{venue} {year}: {len(papers)} links from the official program")
        return papers
    except (ValueError, OSError) as error:
        print(f"::warning::Official supplement unavailable for {venue} {year} ({type(error).__name__})",
              file=sys.stderr)
        return []


def supplements(day):
    sites = [(name, day.year, url) for name, url in venue_sites.sites(day.year).items()]
    # New volumes start during the preceding autumn.
    if day.month >= 9:
        sites.append(("VLDB", day.year + 1, venue_sites.sites(day.year + 1)["VLDB"]))
    with ThreadPoolExecutor(max_workers=3) as pool:
        for result in pool.map(program, sites):
            yield from result


def topics(root):
    base = json.loads((root / "config/interests.json").read_text(encoding="utf-8"))
    extra = json.loads((root / "config/conference-topics.json").read_text(encoding="utf-8"))
    for name, terms in extra.items():
        base["topics"][name].extend(terms)
    return brief.topic_patterns(base)


def catalog(rows, programs, previous, day, patterns):
    # Only new titles acquire today's first-seen date. A late bibliographic edit
    # or a missed HTTP response must not make the same title look newly published.
    old = {conferences.title_key(p["title"]): p for p in previous.get("papers", [])}
    by_url = {p["url"]: p for p in old.values()}
    counts = Counter()
    unique, links = set(), set()
    selected = {}
    for p in [*dblp_papers(rows), *programs]:
        if not day.year - 1 <= p["year"] <= day.year + 1:
            continue
        title, venue, url = p["title"], p["venue"], p["url"]
        key = conferences.title_key(title)
        if (key in unique or url in links or len(key) < 6 or len(title) > 420
                or conferences.PUBLIC_TITLE.search(title) or not conferences.paper_url(url, venue, p["year"])
                or re.match(r"(?:keynote|preface|editorial|tutorial|panel|poster|demo|erratum|retraction)\b", title, re.I)):
            continue
        unique.add(key)
        links.add(url)
        counts[venue] += 1
        text = brief.normalized_text(title)
        matches = [name for name, terms in patterns.items() if any(p.search(text) for p in terms)]
        if not matches:
            continue
        prior = old.get(key) or by_url.get(url)
        if prior and prior["venue"] == venue and prior["year"] == p["year"]:
            p = dict(p, url=prior["url"])
        selected[key] = dict(p, topics=matches, first_seen=prior["first_seen"] if prior else day.isoformat())
    if not selected or len(counts) < min(12, len(previous.get("venues", []))):
        raise ValueError("Insufficient conference coverage, refusing to replace the catalog")
    kept = {p["url"] for p in selected.values()}
    for key, record in old.items():
        if key not in unique and record["url"] not in links | kept and record["year"] >= day.year - 1:
            selected[key] = record
    result = {
        "as_of": day.isoformat(),
        "venues": [{"name": name, "url": page, "scanned": counts[name]} for name, page in conferences.VENUES.items()],
        "papers": sorted(selected.values(), key=lambda x: (x["venue"], -x["year"], x["title"].casefold())),
    }
    return conferences.validate(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    day = datetime.now(brief.SHANGHAI).date()
    with args.records.open(encoding="utf-8") as file:
        data = catalog(map(json.loads, file), supplements(day), conferences.load(root), day, topics(root))
    count = Counter(p["venue"] for p in data["papers"])
    for source in data["venues"]:
        print(f"{source['name']}: {count[source['name']]} matches, {source['scanned']} titles checked")
    print(f"{len(data['papers'])} titles in the proceedings catalog")
    output = args.output or root / conferences.CATALOG
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
