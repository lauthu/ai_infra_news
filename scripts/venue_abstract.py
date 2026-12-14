"""Read one title-matched publisher abstract for a conference shortlist item."""

from html.parser import HTMLParser
import json
import re
import unicodedata
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


MAX_BYTES = 512 * 1024
# Explicit article fields only. Page descriptions often describe the whole event.
FIELDS = {
    "www.usenix.org": ("field-name-field-paper-description", ""),
    "proceedings.mlsys.org": ("paper-abstract", "paper-title"),
    "proceedings.iclr.cc": ("paper-abstract", "paper-title"),
    "papers.nips.cc": ("paper-abstract", "paper-title"),
    "proceedings.mlr.press": ("abstract", ""),
    "iclr.cc": ("abstract-text-inner", "event-title"),
    "sc": ("var-main_text_with_paragraphs", "var-sub_title"),
}
IGNORE = {"script", "style", "nav", "aside", "footer", "noscript", "template"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}


def _key(title):
    text = unicodedata.normalize("NFKC", title).casefold()
    # USENIX sometimes retains BibTeX capitalization braces around acronyms.
    return " ".join(text.replace("{", "").replace("}", "").split()).rstrip(".")


class _Article(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.source = source
        self.stack = []
        self.titles = []
        self.abstracts = []
        self.parts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        if tag == "br":
            self.handle_data(" ")
        if self.stack and self.stack[-1][1] == "skip":
            field = "skip"
        elif tag in IGNORE or "field-label" in classes:
            field = "skip"
        elif self.source == "jats":
            field = "text"
        elif self.stack and self.stack[-1][1]:
            field = self.stack[-1][1]
        else:
            field = ""
            abstract, title = FIELDS[self.source]
            if tag == "meta" and attrs.get("name") == "citation_title":
                self.titles.append(attrs.get("content") or "")
            elif abstract in classes:
                field = "abstract"
                self.abstracts.append([])
            elif title in classes or (self.source == "www.usenix.org" and tag == "h1" and attrs.get("id") == "page-title"):
                field = "title"
                self.titles.append("")
        if tag not in VOID:
            self.stack.append((tag, field))
        if tag in {"p", "jats:p"}:
            self.handle_data(" ")

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        field = self.stack[-1][1] if self.stack else ""
        if field == "title":
            self.titles[-1] += data
        elif field == "abstract":
            self.abstracts[-1].append(data)
        elif self.source == "jats" and field != "skip":
            self.parts.append(data)


def _jats(text):
    parser = _Article("jats")
    parser.feed(text)
    parser.close()
    return "".join(parser.parts)


def _crossref(data, doi, title):
    record = json.loads(data)
    if not isinstance(record, dict) or record.get("status") != "ok":
        return ""
    work = record.get("message")
    if not isinstance(work, dict) or str(work.get("DOI")).casefold() != doi.casefold():
        return ""
    titles = work.get("title")
    if not isinstance(titles, list) or not titles or not isinstance(titles[0], str):
        return ""
    if _key(_jats(titles[0])) != _key(title) or not isinstance(work.get("abstract"), str):
        return ""
    return _jats(work["abstract"])


def _html(data, source, title):
    parser = _Article(source)
    parser.feed(data)
    parser.close()
    if any(field in {"abstract", "title"} for _, field in parser.stack):
        return ""
    if {_key(t) for t in parser.titles} != {_key(title)} or len(parser.abstracts) != 1:
        return ""
    return "".join(parser.abstracts[0])


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Proceedings requests must not redirect")


def fetch(url, title):
    if __package__:
        from .conferences import paper_url
    else:
        from conferences import paper_url

    if not paper_url(url) or not _key(title):
        return ""
    parts = urlsplit(url)
    source = parts.netloc
    if re.fullmatch(r"sc[0-9]{2}\.supercomputing\.org", source):
        source = "sc"
    if source == "doi.org":
        doi = parts.path.lstrip("/")
        target = "https://api.crossref.org/works/" + quote(doi, safe="/")
        media = "application/json"
    elif source in FIELDS:
        target, media = url, "text/html"
    else:
        return ""
    request = Request(target, headers={"User-Agent": "ai_infra_news/1.0 (+https://github.com/lauthu/ai_infra_news)",
                                       "Accept": media})
    with build_opener(_NoRedirect()).open(request, timeout=8) as response:
        if response.status != 200 or response.geturl() != target or response.headers.get_content_type() != media:
            return ""
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return ""
    body = raw.decode("utf-8")
    abstract = _crossref(body, doi, title) if source == "doi.org" else _html(body, source, title)
    text = " ".join(abstract.split())
    return text[:2200] if len(text) >= 30 and _key(text) != _key(title) else ""
