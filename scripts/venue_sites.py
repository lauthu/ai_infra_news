"""Read title and paper links from official conference programs and PVLDB volumes."""

from html.parser import HTMLParser
import json
import re
from urllib.parse import urljoin


def sites(year: int) -> dict[str, str]:
    """PVLDB's volume spans two calendar years. Use its conference year here."""
    short = str(year)[-2:]
    return {
        "OSDI": f"https://www.usenix.org/conference/osdi{short}/technical-sessions",
        "NSDI": f"https://www.usenix.org/conference/nsdi{short}/technical-sessions",
        "MLSys": f"https://proceedings.mlsys.org/paper_files/paper/{year}",
        "ICLR": f"https://iclr.cc/virtual/{year}/papers.html",
        "SC": f"https://sc{short}.supercomputing.org/proceedings/papers/index.html",
        "VLDB": f"https://www.vldb.org/pvldb/volumes/{year - 2007}/",
    }


def _paper_pattern(venue, year):
    if venue in {"OSDI", "NSDI"}:
        program = re.escape(sites(year)[venue].rsplit("/", 1)[0])
        return re.compile(rf"{program}/presentation/(?!keynote(?:-|$))[A-Za-z0-9-]+")
    if venue == "MLSys":
        return re.compile(rf"https://proceedings\.mlsys\.org/paper_files/paper/{year}/hash/"
                          r"[0-9a-f]{32}-Abstract-Conference\.html")
    if venue == "ICLR":
        # The static papers list links oral papers to their poster pages too.
        return re.compile(rf"https://iclr\.cc/virtual/{year}/poster/[0-9]+")
    if venue == "SC":
        program = re.escape(sites(year)[venue].rsplit("/", 1)[0])
        return re.compile(rf"{program}/paper_pages/(?:pap|gbv?)[0-9]+\.html")
    if venue == "VLDB":
        return re.compile(rf"https://www\.vldb\.org/pvldb/vol{year - 2007}/p[0-9]+-[a-zA-Z0-9'-]+\.pdf")
    raise ValueError(f"Unknown conference: {venue}")


class _Program(HTMLParser):
    def __init__(self, venue, year):
        super().__init__()
        self.pattern = _paper_pattern(venue, year)
        self.base = sites(year)[venue]
        self.usenix = venue in {"OSDI", "NSDI"}
        self.in_heading = False
        self.link = None
        self.text = []
        self.papers = {}
        self.volume = str(year - 2007) if venue == "VLDB" else None
        self.in_volume = False

    def handle_starttag(self, tag, attrs):
        if tag == "h2":
            self.in_heading = True
        elif self.volume and tag == "script" and dict(attrs).get("id") == "__NEXT_DATA__":
            self.in_volume = True
            self.text = []
        elif tag == "a" and not self.volume:
            self.link = None
            # USENIX links again to the same paper from the media controls.
            if self.usenix and not self.in_heading:
                return
            href = dict(attrs).get("href") or ""
            try:
                target = urljoin(self.base, href)
            except ValueError:
                return
            if self.pattern.fullmatch(target):
                self.link = target
                self.text = []

    def handle_data(self, data):
        if self.link or self.in_volume:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_heading = False
        elif tag == "a" and self.link:
            self._add(self.link, "".join(self.text))
            self.link = None
        elif tag == "script" and self.in_volume:
            self.in_volume = False
            data = json.loads("".join(self.text))
            try:
                props = data["props"]["pageProps"]
                if str(props["volume"]) != self.volume:
                    raise ValueError("Unexpected PVLDB volume")
                for issue in props["groupedIssues"].values():
                    for paper in issue:
                        url = paper.get("pdf")
                        if isinstance(url, str) and self.pattern.fullmatch(url):
                            self._add(url, paper["title"])
            except (KeyError, TypeError, AttributeError) as exc:
                raise ValueError("Unrecognized PVLDB volume data") from exc

    def _add(self, url, title):
        if isinstance(title, str) and title.strip():
            self.papers.setdefault(url, " ".join(title.split()))


def parse(venue: str, year: int, data: bytes) -> list[dict]:
    """Use year only as the proceedings label. No paper dates are inferred."""
    parser = _Program(venue, year)
    parser.feed(data.decode("utf-8"))
    parser.close()
    if not parser.papers:
        raise ValueError(f"No paper links found for {venue} {year}")
    return [{"venue": venue, "year": year, "title": title, "url": url}
            for url, title in parser.papers.items()]
