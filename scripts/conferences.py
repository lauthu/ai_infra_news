"""Validated, public title index for AI systems proceedings. No abstracts or private state."""

from datetime import date
import json
from pathlib import Path
import re
import unicodedata


STREAMS = {
    "osdi": "OSDI", "nsdi": "NSDI", "asplos": "ASPLOS", "iclr": "ICLR",
    "mlsys": "MLSys", "isca": "ISCA", "pldi": "PLDI", "cgo": "CGO",
    "supercomputer": "ISC High Performance", "sc": "SC", "vldb": "VLDB", "sigmod": "SIGMOD",
    "sosp": "SOSP", "eurosys": "EuroSys", "usenix": "USENIX ATC", "fast": "FAST",
    "hpca": "HPCA", "micro": "MICRO", "ppopp": "PPoPP", "sigcomm": "SIGCOMM",
    "nips": "NeurIPS", "icml": "ICML",
}
VENUES = {name: f"https://dblp.org/db/conf/{key}/index.html" for key, name in STREAMS.items()}
VENUES["VLDB"] = "https://dblp.org/db/journals/pvldb/index.html"
CATALOG = "config/proceedings.json"
USENIX = {"OSDI": "osdi", "NSDI": "nsdi", "FAST": "fast", "USENIX ATC": "atc"}
DOI = {
    "10.1145": {"ASPLOS", "EuroSys", "ISCA", "CGO", "MICRO", "PLDI", "PPoPP", "SC", "SIGCOMM", "SIGMOD", "SOSP"},
    "10.1109": {"ISCA", "CGO", "MICRO", "HPCA", "SC"},
    "10.23919": {"ISC High Performance"},
}
PUBLIC_TITLE = re.compile(r"[\x00-\x1f<>@]|(?:https?:|www\.|javascript:)", re.I)


def title_key(title):
    return "".join(c for c in unicodedata.normalize("NFKC", title).casefold() if c.isalnum())


def paper_url(raw, venue=None, year=None):
    """Restrict links to individual publisher records, including OpenReview's significant query."""
    if not isinstance(raw, str) or not raw.startswith("https://") or len(raw) > 360:
        return False
    if venue is not None and venue not in VENUES:
        return False
    if year is not None and not re.fullmatch(r"20\d\d", str(year)):
        return False
    yyyy = str(year) if year else r"20\d\d"
    yy = str(year)[-2:] if year else r"\d\d"
    url = raw[8:]
    doi = re.fullmatch(r"doi\.org/(10\.[0-9]+)/[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*", url)
    if doi:
        names = DOI.get(doi[1], set())
        return bool(names) and (venue is None or venue in names)
    if re.fullmatch(r"openreview\.net/forum\?id=[a-zA-Z0-9_-]{6,32}", url):
        return venue in (None, "ICLR", "MLSys")
    if venue in (None, "VLDB"):
        volume = str(int(year) - 2007) if year else r"\d+"
        if re.fullmatch(rf"www\.vldb\.org/pvldb/vol{volume}/p[0-9]+-[a-zA-Z0-9'-]+\.pdf", url):
            return True
    for name, slug in USENIX.items():
        if venue in (None, name) and re.fullmatch(
                rf"www\.usenix\.org/conference/{slug}{yy}/presentation/(?!keynote)[a-zA-Z0-9-]+", url):
            return True
    patterns = {
        "ICLR": rf"iclr\.cc/virtual/{yyyy}/poster/\d+",
        "ISC High Performance": r"ieeexplore\.ieee\.org/document/\d+/?",
        "ICML": r"proceedings\.mlr\.press/v\d+/[a-zA-Z0-9-]+\.html",
        "SC": rf"sc{yy}\.supercomputing\.org/proceedings/papers/paper_pages/(?:pap|gbv?)\d+\.html",
    }
    if any(venue in (None, name) and re.fullmatch(rx, url) for name, rx in patterns.items()):
        return True
    hosts = {"MLSys": "proceedings.mlsys.org", "ICLR": "proceedings.iclr.cc", "NeurIPS": "papers.nips.cc"}
    host, _, path = url.partition("/")
    return any(venue in (None, name) and host == site and bool(re.fullmatch(
        rf"paper_files/paper/{yyyy}/hash/[a-f0-9]{{32}}-Abstract-Conference\.html", path))
        for name, site in hosts.items())


def validate(data):
    if not isinstance(data, dict) or set(data) != {"as_of", "venues", "papers"}:
        raise ValueError("Invalid proceedings catalog")
    stamp = date.fromisoformat(data["as_of"])
    names = set()
    for v in data["venues"]:
        name = v["name"]
        if (set(v) != {"name", "url", "scanned"} or name in names or name not in VENUES
                or VENUES[name] != v["url"] or type(v["scanned"]) is not int or v["scanned"] < 0):
            raise ValueError("Unexpected proceedings source")
        names.add(name)
    links, titles = set(), set()
    for p in data["papers"]:
        if set(p) != {"title", "venue", "year", "url", "first_seen", "topics"}:
            raise ValueError("Unexpected fields in a paper record")
        key = title_key(p["title"])
        if (len(key) < 6 or len(p["title"]) > 420 or PUBLIC_TITLE.search(p["title"])
                or type(p["year"]) is not int or p["venue"] not in names
                or not paper_url(p["url"], p["venue"], p["year"]) or p["url"] in links or key in titles
                or date.fromisoformat(p["first_seen"]) > stamp or not isinstance(p["topics"], list)
                or not p["topics"] or any(not re.fullmatch(r"[A-Za-z0-9 -]{2,80}", t) for t in p["topics"])):
            raise ValueError(f"Invalid or duplicate paper {key[:60]}")
        links.add(p["url"])
        titles.add(key)
    return data


def load(root: Path):
    file = root / CATALOG
    if file.is_symlink() or file.parent.is_symlink():
        raise ValueError("Expected a regular proceedings catalog")
    if not file.exists():
        return {}
    if not file.is_file() or file.stat().st_size > 8_000_000:
        raise ValueError("Oversized proceedings catalog")
    return validate(json.loads(file.read_text(encoding="utf-8")))


def pick(catalog, day, archived_ids, titles):
    """Rotate one archival reading suggestion. The proceedings year is not a news timestamp."""
    if not catalog:
        return None
    if __package__:
        from . import collect
    else:
        import collect

    choices = []
    for paper in catalog["papers"]:
        if paper["first_seen"] > day.isoformat() or title_key(paper["title"]) in titles:
            continue
        # One observation per paper even when a weekly update discovers a different landing page.
        first = paper["first_seen"]
        item = collect.item("proceedings", paper["title"], paper["url"], "", "", first + "T00:00:00+08:00")
        if item["id"] in archived_ids:
            continue
        item.update(venue=paper["venue"], venue_year=paper["year"], topics=paper["topics"])
        # Prefer new additions and multi-topic matches. Rotate within the best candidates
        # so an inaccessible paper cannot block the queue day after day.
        choices.append((first, min(day.year, paper["year"]), len(item["topics"]), item["id"], item))
    if not choices:
        return None
    choices.sort(reverse=True)
    return choices[day.toordinal() % min(12, len(choices))][-1]
