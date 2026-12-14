"""Load curated evidence offline and extract bounded, attributed material for new editions."""

from collections import Counter
from datetime import date
import hashlib
from html.parser import HTMLParser
import ipaddress
import json
import math
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

if __package__:
    from . import collect, editorial, result_tables
else:
    import collect
    import editorial
    import result_tables


GROUPS = {
    "outline": ("heading", "body", "source_url"),
    "formulas": ("label", "expression", "context", "source_url"),
    "metrics": ("label", "value", "unit", "baseline", "conditions", "source_url"),
    "figures": ("label", "description", "source_url"),
}
EDITION = r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?:-first|-retrospective)?"
FILE = re.compile(rf"([a-f0-9]{{24}})(?:\.(?:(v[1-9][0-9]*)|({EDITION})))?\.json\Z")
ANCHOR = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}\Z")
TECHNICAL = re.compile(r"\b(?:memory|cache|batch\w*|GPU\w*|model|scheduler|kernel|compiler|GPU|"
                       r"quantiz\w*|latency|throughput|training|inference|interconnect|NCCL|"
                       r"bandwidth|compute|decoder|communication|collective|tensor|parallel\w*)\b", re.I)


def outline_markdown(entries):
    if not entries:
        return ""
    rows = [f"- **{editorial.safe_text(point['heading'])}.** {editorial.safe_text(point['body'])} "
            f"[Evidence]({editorial.public_url(point['source_url'])})" for point in entries]
    return "**Technical outline**\n\n" + "\n".join(rows)


def evidence_id(url):
    return hashlib.sha256(collect.urls(url)[0].encode()).hexdigest()[:24]


def check_url(value):
    if not isinstance(value, str) or len(value) > 2000 or re.search(r"[\s\\\x00-\x1f\x7f]", value):
        raise ValueError("Expected a public source URL")
    parts = urlsplit(value)
    host = parts.hostname or ""
    if (parts.scheme not in {"https", "http"} or not re.fullmatch(r"[A-Za-z0-9.-]+", host)
            or "." not in host or host.endswith((".local", ".localhost", ".internal", ".invalid"))
            or parts.username is not None or parts.password is not None or parts.port not in (None, 80, 443)):
        raise ValueError("Expected a public source host")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        if not re.search(r"\.[A-Za-z]{2,63}$", host):
            raise ValueError("Invalid public source host")
    else:
        if not address.is_global:
            raise ValueError("Private address in public evidence")


def check_citation(url, original):
    check_url(url)
    identity, _, revision = collect.urls(original)
    cited, _, cited_revision = collect.urls(url)
    if identity == cited and revision and cited_revision != revision:
        raise ValueError("The citation must use the same paper revision")


def check_text(value, limit=1200):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or re.search(r"[\x00-\x1f\x7f]", value):
        raise ValueError("Expected bounded, nonempty plain text")


def validate(data):
    if not isinstance(data, dict) or set(data) - ({"source_url", "analysis", "analysis_url", "tags", "result_tables"} | GROUPS.keys()):
        raise ValueError("Unknown technical evidence field")
    check_url(data.get("source_url"))
    if "analysis" in data:
        check_text(data["analysis"])
    if "analysis_url" in data:
        check_citation(data["analysis_url"], data["source_url"])
        if "analysis" not in data:
            raise ValueError("analysis_url requires analysis")
    if "result_tables" in data:
        result_tables.validate(data["result_tables"])
        for table in data["result_tables"]:
            check_citation(table["source_url"], data["source_url"])
            if evidence_id(table["source_url"]) != evidence_id(data["source_url"]):
                raise ValueError("The table must identify the original paper")
    tags = data.get("tags", [])
    if not isinstance(tags, list) or len(tags) > 10:
        raise ValueError("Expected up to ten tags")
    for tag in tags:
        check_text(tag, 64)
    for group, fields in GROUPS.items():
        entries = data.get(group, [])
        if not isinstance(entries, list) or len(entries) > 6:
            raise ValueError(f"Expected up to six {group}")
        for entry in entries:
            required = set(fields)
            optional = {"metrics": {"baseline_value"}, "formulas": {"latex"}}.get(group, set())
            if not isinstance(entry, dict) or not required <= set(entry) <= required | optional:
                raise ValueError(f"Invalid {group} entry fields")
            for key, value in entry.items():
                if key == "source_url":
                    check_citation(value, data["source_url"])
                elif key in ("value", "baseline_value"):
                    if type(value) not in (int, float) or abs(value) > 1e100 or not math.isfinite(value):
                        raise ValueError("Expected a finite metric value")
                else:
                    check_text(value)
    return data


def check_edition(slug):
    if not isinstance(slug, str) or not re.fullmatch(EDITION, slug):
        raise ValueError("Expected a dated edition slug")
    date.fromisoformat(slug[:10])


def read_file(root, path):
    if (path.parent != root / "evidence" or path.is_symlink() or path.parent.is_symlink()
            or not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_size > 65536):
        raise ValueError("Expected a bounded, regular evidence file")
    name = FILE.fullmatch(path.name)
    if not name:
        raise ValueError("Invalid evidence filename")
    data = validate(json.loads(path.read_text(encoding="utf-8")))
    revision = collect.urls(data["source_url"])[2]
    if evidence_id(data["source_url"]) != name[1]:
        raise ValueError("Evidence filename does not match the source")
    if revision:
        if name[3] or (name[2] and name[2] != revision):
            raise ValueError("Evidence filename does not match the arXiv revision")
    else:
        check_edition(name[3])
    return data


def load_evidence(root: Path, original_url: str, edition_slug=None) -> dict:
    identity = evidence_id(original_url)
    revision = collect.urls(original_url)[2]
    if revision:
        names = [identity + ".json", f"{identity}.{revision}.json"]
    elif edition_slug is None:
        return {}
    else:
        check_edition(edition_slug)
        names = [f"{identity}.{edition_slug}.json"]
    for name in names:
        path = root / "evidence" / name
        if path.exists() or path.is_symlink():
            data = read_file(root, path)
            if collect.urls(data["source_url"])[2] == revision:
                return data
    return {}


class PaperHTML(HTMLParser):
    """Select anchored display equations and captioned figures from arXiv LaTeXML HTML."""

    def __init__(self, url):
        super().__init__()
        self.url = url
        self.stack = []
        self.headings = {}
        self.capture = None
        self.formulas = []
        self.equation_parts = Counter()
        self.captions = {"figure": [], "table": []}

    def section(self):
        return next((a for t, a, _ in reversed(self.stack) if t == "section" and a), "")

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in editorial.VOID:
            return
        classes = (attrs.get("class") or "").split()
        anchor = attrs.get("id") or ""
        if self.capture is None:
            if re.fullmatch("h[1-6]", tag):
                self.capture = ("heading", tag, self.section(), [])
            elif tag in {"figcaption", "caption"}:
                for _, owner, cls in reversed(self.stack):
                    kind = "table" if "ltx_table" in cls else "figure" if "ltx_figure" in cls else ""
                    if kind and ANCHOR.fullmatch(owner):
                        self.capture = (kind, tag, owner, [])
                        break
        if tag == "math" and attrs.get("display") == "block":
            owner = next((a for _, a, cls in reversed(self.stack) if "ltx_equation" in cls and ANCHOR.fullmatch(a)), "")
            # A missing or unusable second operand still makes the first one incomplete.
            self.equation_parts[owner] += 1
            expression = " ".join((attrs.get("alttext") or "").split())
            heading = self.headings.get(self.section())
            if (owner and heading and 3 <= len(expression) <= 500 and
                    not re.search(r"\\(?:href|url|include|input|write|html)\b", expression, re.I)):
                self.formulas.append((heading, owner, expression))
        self.stack.append((tag, anchor, classes))

    def handle_data(self, text):
        if self.capture and not any(t in {"math", "script", "style"} for t, _, _ in self.stack):
            self.capture[3].append(text)

    def handle_endtag(self, tag):
        if self.capture and self.capture[1] == tag:
            what, _, anchor, parts = self.capture
            value = " ".join("".join(parts).split())
            if what == "heading":
                if anchor:
                    self.headings[anchor] = value[:150]
            elif value and self.headings.get(self.section()):
                self.captions[what].append((self.headings[self.section()], anchor, value))
            self.capture = None
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            for index in range(len(self.stack) - 1, -1, -1):
                if self.stack[index][0] == tag:
                    del self.stack[index:]
                    break

    def selected(self, title):
        terms = {w for w in re.findall("[a-z]{4,}", title.lower()) if w not in {"with", "using", "from", "that"}}

        def rank(record):
            heading, _, text = record
            score = 2 * bool(re.search(r"method|design|implementation|evaluation|result|benchmark|experiment|model|architecture|algorithm", heading, re.I))
            score -= 3 * bool(re.search(r"related work|introduction|background|appendix|reference", heading, re.I))
            return score + len(terms.intersection(re.findall("[a-z]{4,}", (heading + " " + text).lower())))

        data = {}
        equations = []
        unfinished = {a for _, a, cls in self.stack if "ltx_equation" in cls}
        for heading, anchor, expression in sorted(self.formulas, key=rank, reverse=True):
            if len(equations) == 2:
                break
            # A single anchor with several rows is an equation group. Do not present a partial expression.
            if self.equation_parts[anchor] != 1 or anchor in unfinished:
                continue
            number = re.search(r"(?:^|\.)E(\d+)$", anchor)
            equations.append({"label": f"Equation {number[1]}" if number else "Display equation",
                              "expression": expression, "context": f'The authors give this equation in “{heading}”.',
                              "source_url": self.url + "#" + anchor})
        if equations:
            data["formulas"] = equations
        for kind, candidates in self.captions.items():
            for heading, anchor, caption in sorted(candidates, key=rank, reverse=True):
                pattern = r"^(Fig(?:ure)?\.?|Table)\s*([A-Z]?\d+[a-z]?)[.:\s]+(.+)"
                parts = re.match(pattern, caption, re.I)
                if not parts:
                    continue
                words = parts[3].split()
                excerpt = " ".join(words[:7]) + ("…" if len(words) > 7 else "")
                data.setdefault("figures", []).append({
                    "label": f"{parts[1]} {parts[2]}", "source_url": self.url + "#" + anchor,
                    "description": f'In “{heading}”, the authors caption this {kind} “{excerpt}”.',
                })
                break
        return data


def paper_details(url, title, html=None):
    identity, _, revision = collect.urls(url)
    if not revision or not identity.startswith("https://arxiv.org/abs/"):
        return {}
    source = identity.replace("/abs/", "/html/") + revision
    try:
        if html is None:
            request = Request(source, headers={"User-Agent": "ai_infra_news/1.0 (technical evidence)", "Accept": "text/html"})
            with build_opener(editorial.SourceRedirect("arxiv")).open(request, timeout=8) as response:
                if response.geturl() != source or response.headers.get_content_type() != "text/html":
                    return {}
                html = response.read(2 * 1024 * 1024).decode("utf-8", errors="replace")
        parser = PaperHTML(source)
        parser.feed(html)
        parser.close()
        data = parser.selected(title)
        tables = result_tables.extract(html, source)
        if tables:
            data["result_tables"] = tables
            anchors = {t["source_url"] for t in tables}
            figures = [f for f in data.get("figures", []) if f["source_url"] not in anchors]
            if figures:
                data["figures"] = figures
            else:
                data.pop("figures", None)
        return data
    except editorial.FAILING:
        return {}


def supplement(root, item, coverage, editing, edition_slug=None):
    """Return one new evidence path and its contents; curated or existing files always win."""
    url = item["url"]
    if load_evidence(root, url, edition_slug):
        return None
    data = {"source_url": url}
    if item["source"] == "arxiv":
        data.update(paper_details(url, item["title"], editing.get("paper_html")))
    if editing.get("outline"):
        data["outline"] = editing["outline"]
    if editing.get("deep"):
        data["analysis"] = editing["why"]
        data["analysis_url"] = editing["analysis_url"]
        if editing.get("metrics"):
            data["metrics"] = editing["metrics"]
        if editing.get("figures") and not data.get("figures"):
            data["figures"] = editing["figures"]
    quote = editing.get("quote", "").strip()
    if (coverage in {"Publisher abstract", "Selected paragraphs from the original", "Publisher page description"}
            and not editorial.CJK.search(quote) and TECHNICAL.search(quote)):
        if editing["mode"] == "local model":
            # The editor selected a supporting passage and validated its English paraphrase.
            data["analysis"] = editing["why"]
        elif (not quote.startswith("…") and not quote.endswith("…") and quote.endswith((".", "!", "?"))
              and 4 <= len(quote.split()) <= 18):
            data["analysis"] = f'The publisher writes, “{quote}”'
        if "analysis" in data:
            data["analysis_url"] = url
    if len(data) < 2:
        return None
    tags = list(dict.fromkeys(item.get("topics", [])))[:10]
    if tags:
        data["tags"] = tags
    try:
        validate(data)
    except ValueError:
        # Unusable publisher material should not prevent the rest of the edition from being archived.
        return None
    return serialize(root, data, edition_slug)


def serialize(root, data, edition_slug):
    """Name and encode one validated sidecar using the archive's revision rules."""
    url = data["source_url"]
    key = evidence_id(url)
    revision = collect.urls(url)[2]
    if revision:
        relative = f"evidence/{key}.json"
        if (root / relative).exists():
            relative = f"evidence/{key}.{revision}.json"
    else:
        check_edition(edition_slug)
        relative = f"evidence/{key}.{edition_slug}.json"
    return relative, json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
