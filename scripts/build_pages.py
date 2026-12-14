"""Render the public, English reading brief from the archive’s English digest Markdown."""

import argparse
from dataclasses import dataclass
from datetime import date
import html
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from typing import Optional
from urllib.parse import quote, urlsplit

if __package__:
    from .public_text import plain, search_fields
    from .revisions import current_records, reviewed
    from .formula_mathml import formula_html
    from . import conference_study, conferences, wechat
    from .technical_evidence import evidence_id, load_evidence, outline_markdown
else:
    from public_text import plain, search_fields
    from revisions import current_records, reviewed
    from formula_mathml import formula_html
    import conference_study
    import conferences
    import wechat
    from technical_evidence import evidence_id, load_evidence, outline_markdown


DAY_FILE = re.compile(r"(\d{4}-\d{2}-\d{2})\.md")
REVIEW_FILE = re.compile(r"(\d{4}-\d{2}-\d{2})\.retrospective\.md")
FIRST_FILE = "2026-12-11.first.md"
CARD = r"\[Source note\]\(\.\./(?P<card>sources/\d{4}-\d{2}/[A-Za-z0-9_-]+\.md)\)"
CARD_NAME = re.compile(r"sources/(?P<month>[0-9]{4}-[0-9]{2})/(?P<day>(?P=month)-[0-9]{2})-"
                       r"(?P<id>[a-f0-9]{24})-[a-f0-9]{8}\.md")
SOURCE_REPOSITORY = "https://github.com/lauthu/ai_infra_news/blob/main/"
VENUE_NAMES = "|".join(map(re.escape, conferences.VENUES))
META = (r"\*(?:arXiv|vLLM Blog|NVIDIA Developer Blog|Meituan Tech|SGLang releases|vLLM releases|"
        rf"FlashInfer releases|Reading inbox|WeChat|(?P<venue>{VENUE_NAMES}) (?P<year>20[0-9]{{2}})); "
        r"(?P<coverage>verified wechat article text|attributed wechat feed excerpt|publisher abstract|selected paragraphs from the original|"
        r"publisher page description|feed excerpt|title and link only|reviewed original article|upstream commit comparison); "
        r"(?P<method>local model|source excerpt|metadata|editorial review)\.\*")
FALLBACK_METHODS = frozenset(("local model", "source excerpt", "metadata"))
CONFERENCE_METHODS = {("reviewed original article", "editorial review"),
                      ("publisher abstract", "local model"), ("publisher abstract", "source excerpt")}
ORIGINAL_LINK = r" · \[Original source\]\((?P<original>https://[^\s()<>]+)\)"
TRAILER = re.compile(r"(.+?) " + META + r" " + CARD + ORIGINAL_LINK)
FIRST_TRAILER = re.compile(r"(.+?) " + CARD + r" · \[(?:Paper, section \d+(?:\.\d+)*|Figure \d+)\]"
                           r"\((?P<original>https://[^\s()<>]+)\)")
END = {"related reading", "further reading", "coverage", "collection coverage", "reader notes",
       "personal notes", "my notes", "private notes", "internal notes", "notes", "comments", "annotations"}
RELEASES = {"sgl-project/sglang": "SGLang", "vllm-project/vllm": "vLLM", "flashinfer-ai/flashinfer": "FlashInfer"}


@dataclass(frozen=True)
class Item:
    title: str
    paragraphs: tuple
    publisher: str
    url: str
    published_date: str = ""
    card: str = ""
    outline_block: str = ""
    method: str = ""
    venue: str = ""
    venue_year: Optional[int] = None


@dataclass(frozen=True)
class Edition:
    day: date
    first: bool
    items: tuple
    window_start: Optional[date] = None
    scope: tuple = ()
    highlights: tuple = ()
    arxiv_queries: tuple = ()

    @property
    def is_daily(self):
        return not self.first and not self.window_start

    @property
    def slug(self):
        if self.window_start:
            return f"{self.day.isoformat()}-retrospective"
        return self.day.isoformat() + ("-first" if self.first else "")

    @property
    def label(self):
        if self.window_start:
            return f"{self.window_start:%b %d} – {self.day:%b %d, %Y} · Retrospective"
        return f"{self.day:%B} {self.day.day}, {self.day.year}" + (" · First edition" if self.first else "")


def original(raw):
    if conferences.paper_url(raw):
        return "Conference", raw
    if raw.startswith("https://mp.weixin.qq.com/"):
        cleaned = wechat.canonical_article(raw)
        if cleaned and (wechat.article_biz(cleaned) or re.fullmatch(r"/s/[A-Za-z0-9_-]{16,64}", urlsplit(cleaned).path)):
            return "WeChat", cleaned
        return None
    if not raw.isascii() or not re.fullmatch(r"https://[A-Za-z0-9./_#~-]+", raw):
        return None
    try:
        u = urlsplit(raw)
    except ValueError:
        return None
    host, path = u.netloc, u.path
    if u.scheme != "https" or raw != u.geturl() or "//" in path or ".." in path:
        return None
    if host == "arxiv.org" and re.fullmatch(r"/(?:abs|html)/\d{4}\.\d{4,5}(?:v[1-9]\d*)?/?", path):
        if not u.fragment or re.fullmatch(r"S\d+(?:\.(?:SS?|F|T)\d+)*", u.fragment):
            return "arXiv", raw
    if host in {"vllm.ai", "blog.vllm.ai"} and (
            re.fullmatch(r"/blog/[A-Za-z0-9][A-Za-z0-9._-]{1,180}/?", path)
            or re.fullmatch(r"/\d{4}/\d{2}/\d{2}/[A-Za-z0-9_-]+\.html", path)):
        if not u.fragment or u.fragment in {"performance", "evaluation", "benchmarks", "results"}:
            return "vLLM", raw
    if u.fragment:
        return None
    if host == "developer.nvidia.com" and re.fullmatch(r"/blog/[a-z0-9][a-z0-9-]{1,180}/?", path):
        return "NVIDIA Developer Blog", raw
    if host == "tech.meituan.com" and re.fullmatch(
            r"/\d{4}/\d{2}/\d{2}/[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*\.html", path):
        return "Meituan Tech", raw
    if host == "github.com":
        for repo, name in RELEASES.items():
            if re.fullmatch("/" + re.escape(repo) + r"/releases/tag/[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", path):
                return name + " releases", raw
    return None


def parse_edition(text, day, first=False, report=None):
    lines = text.splitlines()
    expected = (f"# AI infrastructure digest · {day:%B} {day.day}, {day.year} · First edition"
                if first else f"# AI infrastructure reading brief · {day}")
    if not lines or lines[0] != expected:
        if report:
            report(f"{day}: skipped an unrecognized edition header")
        return None
    sections, current = [], None
    for line in lines[1:]:
        if line.startswith("## "):
            title = line[3:]
            if title.casefold() in END:
                break
            current = (title, [])
            sections.append(current)
        elif (line.startswith(("**Read further**", "**Coverage**", "[First edition](",
                              "[Earlier Chinese edition](", "[Original Chinese edition]("))):
            break
        elif current is not None:
            current[1].append(line)
    items = []
    for title, body in sections:
        body = "\n".join(body).strip().split("\n\n")
        published = ""
        outline_block = ""
        if not first and len(body) >= 4 and body[-2] == "**Technical outline**":
            outline_block = "\n\n".join(body[-2:])
            body = body[:-2]
        if not first and len(body) == 3 and re.fullmatch(r"Published \d{4}-\d{2}-\d{2}", body[0]):
            try:
                day_of_source = date.fromisoformat(body.pop(0)[10:])
            except ValueError:
                continue
            if day_of_source > day:
                continue
            published = day_of_source.isoformat()
        if len(body) != (1 if first else 2) or any("\n" in block for block in body):
            continue
        match = (FIRST_TRAILER if first else TRAILER).fullmatch(body[-1])
        if not match:
            continue
        source = original(match["original"])
        venue = "" if first else match["venue"] or ""
        year = int(match["year"]) if venue else None
        if venue:
            if ((match["coverage"], match["method"]) not in CONFERENCE_METHODS
                    or not conferences.paper_url(match["original"], venue, year)):
                continue
            source = (f"{venue} {year}", match["original"])
        elif source and source[0] == "Conference":
            # A catalog URL cannot turn an inbox item or generic feed excerpt into a conference note.
            continue
        body = body[:-1] + [match[1]]
        content = [plain(field) for field in [title] + body]
        if source and all(content):
            items.append(Item(content[0], tuple(content[1:]), *source, published, match["card"], outline_block,
                              method=match["method"] if not first else "", venue=venue, venue_year=year))
    omitted = len(sections) - len(items)
    if omitted and report:
        report(f"{day}: omitted {omitted} unrecognized or unsafe item section(s)")
    return Edition(day, first, tuple(items)) if items else None


def parse_retrospective(text, day):
    """Read an explicitly dated review. Publication dates belong to the original sources."""
    sections = re.split(r"^## ", text.strip(), flags=re.M)
    preamble = sections[0].splitlines()
    header = re.fullmatch(r"# AI infrastructure retrospective · (\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})",
                          preamble[0] if preamble else "")
    if not header or header[2] != day.isoformat():
        raise ValueError("Retrospective title must match its edition date")
    start = date.fromisoformat(header[1])
    scope, highlights, items, queries = [], [], [], []
    for line in filter(None, preamble[1:]):
        if line.startswith("**Scope** — "):
            note = plain(line[len("**Scope** — "):])
            if note:
                scope.append(note)
                continue
        query = re.fullmatch(r"\*\*arXiv query\*\* — ([A-Za-z ]{1,70}) · `([A-Za-z0-9 .:\"()\[\]-]{1,500})`", line)
        if query:
            queries.append((query[1], query[2]))
            continue
        mark = re.fullmatch(r"- \[(.+?)\]\(#item-([0-9a-f]{24})\)", line)
        if mark and plain(mark[1]):
            highlights.append((plain(mark[1]), mark[2]))
            continue
        raise ValueError("Unknown public retrospective preamble")
    trailer = re.compile(r"(.+?) " + CARD + ORIGINAL_LINK)
    for section in sections[1:]:
        title, *body = section.strip().split("\n\n")
        anchor = None
        if body and body[0].startswith('<a id='):
            anchor = re.fullmatch(r'<a id="item-([a-f0-9]{24})"></a>', body.pop(0))
            if not anchor:
                raise ValueError("Invalid retrospective source anchor")
        if len(body) != 3 or not re.fullmatch(r"Published \d{4}-\d{2}-\d{2}", body[0]):
            raise ValueError(f"Missing publication date or paragraphs in {title}")
        published = date.fromisoformat(body[0][10:])
        tail = trailer.fullmatch(body[2])
        source = original(tail["original"]) if tail else None
        if (not source or source[0] == "Conference" or not start <= published <= day
                or (anchor and anchor[1] != evidence_id(source[1]))):
            raise ValueError(f"Invalid public source or date for {title}")
        fields = [plain(t) for t in (title, body[1], tail[1])]
        if not all(fields):
            raise ValueError(f"Invalid public retrospective prose for {title}")
        items.append(Item(fields[0], tuple(fields[1:]), *source, published.isoformat(), tail["card"]))
    ids = {evidence_id(item.url) for item in items}
    if not items or not scope or any(key not in ids for _, key in highlights):
        raise ValueError("Retrospective needs entries, coverage and valid highlight targets")
    return Edition(day, False, tuple(items), start, tuple(scope), tuple(highlights), tuple(queries))


def read_editions(root, report=None):
    digest_dir = root / "digests"
    if digest_dir.is_symlink() or not digest_dir.is_dir():
        raise ValueError("Expected a regular digests directory")
    editions = []
    directory = os.open(digest_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with os.scandir(directory) as entries:
            names = [entry.name for entry in entries]
        for name in names:
            matched = DAY_FILE.fullmatch(name)
            first = name == FIRST_FILE
            review = REVIEW_FILE.fullmatch(name)
            if not (matched or first or review):
                continue
            info = os.stat(name, dir_fd=directory, follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 160_000:
                if report:
                    report(f"{name[:10]}: skipped a non-regular, linked or oversized input")
                continue
            with os.fdopen(os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=directory), "rb") as file:
                opened = os.fstat(file.fileno())
                if (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino) or opened.st_nlink != 1:
                    raise ValueError("Digest changed during build")
                data = file.read(160_001)
            if len(data) > 160_000:
                continue
            try:
                day = date.fromisoformat(name[:10])
                text = data.decode("utf-8")
                result = parse_retrospective(text, day) if review else parse_edition(text, day, first, report)
            except (UnicodeError, ValueError):
                if review:
                    raise
                if report:
                    report(f"{name[:10]}: skipped invalid date or encoding")
                continue
            if result:
                editions.append(result)
    finally:
        os.close(directory)
    if not editions:
        raise ValueError("No eligible English digest items to publish")
    return sorted(editions, key=lambda e: (e.day, e.is_daily, not e.first), reverse=True)


CSS = """*{box-sizing:border-box}
:root{color-scheme:light;--fg:#20262c;--muted:#4e5965;--link:#17598c;--rule:#d7dde2;--bg:#fff;--soft:#f5f7f9}
body{margin:0;color:var(--fg);background:var(--bg);font:1rem/1.6 Inter,system-ui,sans-serif}
a{color:var(--link);text-underline-offset:.16em;overflow-wrap:anywhere}a:hover{text-decoration-thickness:2px}
:focus-visible{outline:3px solid #af6722;outline-offset:3px}.skip{position:absolute;left:1rem;top:-5rem;background:white;padding:.4rem}.skip:focus{top:.25rem}
.wrap{width:min(76rem,100% - 2.5rem);margin:auto}.mast{border-bottom:1px solid var(--rule)}
.mast .wrap{display:flex;align-items:center;flex-wrap:wrap;gap:0 1.25rem}
.brand{font-size:1.05rem;font-weight:700;color:var(--fg);margin-right:auto;text-decoration:none;padding:.7rem 0}
.mast nav{display:flex;align-self:stretch;gap:1.25rem;font-size:.92rem}
.mast nav a{display:flex;align-items:center;justify-content:center;border-bottom:2px solid transparent;
text-decoration:none;color:var(--muted);padding:.75rem 0;line-height:1.3;overflow-wrap:normal}
.mast nav a:hover{color:var(--link);border-color:var(--rule)}
.mast nav a[aria-current]{color:var(--link);font-weight:650;border-color:currentColor}
.daily{max-width:65rem;margin-block:2rem 4rem}
.daily-title,.months,.date-nav{display:flex;align-items:center;flex-wrap:wrap;gap:.5rem 1.2rem}
.daily-title{justify-content:space-between;margin-bottom:1.25rem}.daily-title h1{margin:0}
.months,.date-nav{margin-bottom:1rem;font-size:.9rem;font-variant-numeric:tabular-nums}
.day,.special{display:grid;grid-template-columns:13rem minmax(0,1fr);gap:.75rem 1.5rem;
border-top:1px solid var(--rule);padding:1.25rem 0;scroll-margin-top:1rem}
.daily ul{list-style:none;margin:0;padding:0}
.daily h2{font-size:1.12rem;margin:0 0 .25rem}.daily h2 a{color:inherit;text-decoration:none}
.daily h2 a:hover{text-decoration:underline}.read-day,.daily-title a{font-size:.92rem}
.read-day{display:inline-block;margin-top:.4rem}
.daily li{line-height:1.45;scroll-margin-top:1rem}
.daily li+li{margin-top:.9rem}
.daily li:target{background:var(--soft);outline:.35rem solid var(--soft)}
.headline{font-weight:550;text-decoration:none}.headline:hover{text-decoration:underline}
.preview summary{cursor:pointer;font-size:.84rem;color:var(--link);padding-top:.15rem;list-style:none}
.preview summary::-webkit-details-marker{display:none}
.preview summary span{color:var(--muted);margin-right:.7rem}
.preview summary::after{content:" ▸"}.preview[open] summary::after{content:" ▾"}
.preview p{font-size:.95rem;line-height:1.55;overflow-wrap:anywhere}
.mobile-nav{display:none}
.doc{display:grid;grid-template-columns:minmax(12rem,16rem) minmax(0,50rem);gap:clamp(1.7rem,4vw,4rem);margin-block:2rem}
.side{border-right:1px solid var(--rule);padding-right:1.25rem;font-size:.89rem}.side h2{font-size:.9rem;margin:0 0 .4rem}
.side ul,.results{list-style:none;padding:0;margin:0}.side li{margin:.3rem 0}
.past-item:not(:target){display:none}
main{min-width:0}h1,h2,h3,h4{line-height:1.3;color:var(--fg);overflow-wrap:anywhere}
h1{font-size:clamp(1.6rem,4vw,2.05rem);margin:0 0 1.25rem}h2{font-size:1.25rem;margin:0 0 .6rem}
h3{font-size:1rem;margin:1.3rem 0 .4rem}p{margin:.55rem 0}article{border-top:1px solid var(--rule);padding:1.15rem 0 1.5rem;scroll-margin-top:.8rem}
article h2 a{color:inherit;text-decoration:none}article h2 a:hover{text-decoration:underline}.source,.meta,figcaption,.count{font-size:.88rem;color:var(--muted)}
.tags{display:flex;flex-wrap:wrap;gap:.25rem .75rem;list-style:none;padding:0;margin:.4rem 0;font-size:.85rem}
.note h2{font-size:1.05rem;margin:1.35rem 0 .35rem}.note p{overflow-wrap:anywhere}
.original{margin-top:1rem}.original summary{cursor:pointer;font-size:.9rem;color:var(--muted)}
.table-wrap{overflow-x:auto;max-width:100%}table{border-collapse:collapse;width:100%;margin:.4rem 0 .9rem;text-align:left;font-size:.89rem}
th,td{border:1px solid var(--rule);padding:.45rem .55rem;vertical-align:top}th{background:var(--soft);font-weight:600}
caption{font-weight:600;text-align:left;margin:.4rem 0}figure{margin:.8rem 0}figure p{margin:.25rem 0}pre{background:var(--soft);border-left:3px solid var(--rule);margin:.35rem 0;padding:.65rem .8rem;white-space:pre-wrap;overflow-wrap:anywhere}
pre,code{font:.91rem/1.5 ui-monospace,monospace}.chart{background:var(--soft);border-left:3px solid #bcc9d5;padding:.6rem .85rem;margin:.7rem 0 1rem}
.chart figcaption{font-weight:600;color:var(--fg)}.chart-scale{font-size:.78rem;color:var(--muted)}
.measure-title{font-size:.88rem;font-weight:600;margin:.65rem 0 .1rem}.pair{display:grid;grid-template-columns:4rem minmax(3rem,16rem) auto;align-items:center;gap:.08rem .5rem;font-size:.82rem;color:var(--muted);font-variant-numeric:tabular-nums}
meter{width:100%;height:.5rem;appearance:none;border:0;background:#e0e5eb;border-radius:0}
meter::-webkit-meter-bar{border:0;border-radius:0;background:#e0e5eb;height:.5rem}
meter::-webkit-meter-optimum-value{background:#7790a6}.reported::-webkit-meter-optimum-value{background:#27668e}
meter::-moz-meter-bar{background:#7790a6}.reported::-moz-meter-bar{background:#27668e}
input[type=search]{font:inherit;padding:.5rem .65rem;border:1px solid #79848d;border-radius:.2rem;max-width:32rem;width:100%}
.equation{max-width:100%;overflow-x:auto;margin:.45rem 0;padding:.45rem .2rem;font-size:1.12rem}
.equation math{width:max-content;margin-inline:0}.equation-source{font-size:.85rem;color:var(--muted)}
.search{max-width:56rem;margin-block:2rem}.search label{display:block;font-weight:600;margin-bottom:.3rem}
.search select{font:inherit;max-width:100%;padding:.4rem;border:1px solid #79848d;border-radius:.2rem;background:var(--bg);color:inherit}
.search .scope{display:flex;gap:.5rem 1rem;align-items:center;flex-wrap:wrap;margin:.75rem 0}
.search .scope label{margin:0;font-size:.9rem}
.results li{border-top:1px solid var(--rule);padding:.9rem 0}.results h2{font-size:1.05rem;margin-bottom:.25rem}
.outline{padding-inline-start:1.35rem}.outline li{margin:.5rem 0}
.info section{border-top:1px solid var(--rule);margin-top:1.5rem;padding-top:1.25rem;scroll-margin-top:1rem}
.info li{margin:.3rem 0}.info time{font-variant-numeric:tabular-nums;color:var(--muted)}
.catalog{border-top:1px solid var(--rule);padding:.65rem 0}.catalog summary{cursor:pointer;font-weight:600}
.catalog summary span{font-size:.88rem;font-weight:400;color:var(--muted)}.catalog li{margin:.5rem 0}
.catalog ol{padding-left:1.8rem}
.count{margin:.5rem 0 1.15rem}[hidden]{display:none!important}
@media(max-width:48rem){
.wrap{width:calc(100% - 2rem)}
.mast .wrap{display:block}.brand{display:inline-block;padding:.6rem 0 .1rem}
.mast nav{gap:.75rem;justify-content:space-between;font-size:.86rem}
.mast nav a{text-align:center;padding:.6rem 0}
.daily,.doc,.search{margin-block:1.25rem}.daily-title{margin-bottom:.85rem}
.day,.special{grid-template-columns:minmax(0,1fr);padding:1rem 0}
.day header{display:grid;grid-template-columns:1fr auto;align-items:baseline;gap:0 .5rem}
.day .meta{grid-column:1}.read-day{grid-column:2;grid-row:1;margin-top:0}
.doc{display:flex;flex-direction:column-reverse;gap:1rem}
.side{border:0;border-top:1px solid var(--rule);padding:1rem 0}
.mobile-nav{display:inline-block;margin-bottom:.85rem;font-size:.9rem}.doc h1{margin-bottom:.4rem}
.date-nav{gap:.4rem .85rem;font-size:.85rem}
}
@media(max-width:29rem){
.mast nav{gap:.4rem;font-size:.81rem}
.mast nav a{max-width:min-content}
}
@media(max-width:32rem){.metric-table thead{position:absolute;clip-path:inset(100%);width:1px;height:1px;overflow:hidden}
.metric-table,.metric-table tbody,.metric-table tr,.metric-table td,.metric-table th{display:block}
.metric-table caption{display:block}.metric-table tr{border:1px solid var(--rule);margin-bottom:.6rem}
.metric-table td,.metric-table th{border:0}.metric-table td{display:grid;grid-template-columns:4.5rem 1fr;gap:.45rem}
.metric-table td::before{content:attr(data-label);font-weight:600}}
@media print{.mast nav,.side,.skip,.tags,.pair,.mobile-nav,.date-nav,.months,.read-day{display:none}.doc{display:block}.wrap{width:auto}a{color:inherit}}"""


TAG_PATTERNS = {
    "KV cache": r"\bkv[ -]cach|\bprefix cach", "Pipeline parallelism": r"\bpipeline[ -]parallel|pipeline stage",
    "Speculative decoding": r"\bspeculative|\bdrafts? (?:and|length)", "Inference serving": r"\bserving\b",
    "GPU kernels": r"\bkernel[s]?\b", "Communication": r"\bnccl\b|\bcollective communication\b",
    "Quantization": r"\bquantiz|\bfp8\b|\bnvfp4\b", "Distributed training": r"\bdistributed training\b",
    "Generative recommendation": r"\bgenerative (?:recommendation|retrieval)\b",
}


def related_citation(citation, source):
    """Evidence may link into the cited work or its public release repository."""
    if wechat.canonical_article(source):
        return citation == wechat.canonical_article(source)
    base, _, anchor = citation.partition("#")
    if anchor and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}", anchor):
        return False
    if conferences.paper_url(source):
        # OpenReview papers share a path. Their query string identifies the work.
        return base == source
    cited = urlsplit(source)
    dest = urlsplit(base)
    if original(base) and cited.netloc == dest.netloc:
        path = cited.path.rstrip("/")
        other = dest.path.rstrip("/")
        if cited.netloc == "arxiv.org":
            return path.split("/")[-1] == other.split("/")[-1]
        return path == other
    if cited.netloc == "github.com" and base.startswith("https://github.com/"):
        repo = "/".join(cited.path.split("/")[1:3])
        return repo in RELEASES and bool(re.fullmatch(
            rf"https://github\.com/{re.escape(repo)}/(?:pull/[1-9]\d*|commit/[a-fA-F0-9]{{40}})", base))
    return False


def source_card_url(root, relative, key):
    """Link only ID-bound, conventionally named public cards. Never read their contents."""
    name = CARD_NAME.fullmatch(relative)
    if not name or name["id"] != key:
        return None
    try:
        date.fromisoformat(name["day"])
        card = root / relative
        if card.parent.parent.is_symlink() or card.parent.is_symlink():
            return None
        info = card.lstat()
    except (ValueError, OSError):
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        return None
    return SOURCE_REPOSITORY + relative


def make_records(root, editions, accounts=()):
    """Each appearance has its own record so revisions retain their evidence and reading context."""
    reviews = root / "reviews"
    has_reviews = reviews.is_dir()
    if reviews.is_symlink() or (reviews.exists() and not has_reviews):
        raise ValueError("Expected a regular reviews directory")
    if has_reviews:
        if __package__:
            from .news_reviews import review_for
        else:
            from news_reviews import review_for

    records, appearances = [], {}
    by_biz = {a["biz"]: a for a in accounts}
    for edition in editions:
        seen = set()
        for item in edition.items:
            key = evidence_id(item.url)
            if key in seen:
                raise ValueError(f"Duplicate source within the {edition.slug} edition")
            seen.add(key)
            evidence = load_evidence(root, item.url, edition.slug)
            outline = evidence.get("outline", [])
            if item.outline_block and outline_markdown(outline) != item.outline_block:
                raise ValueError(f"Digest outline differs from the source evidence for {key}")
            citations = [evidence["analysis_url"]] if evidence.get("analysis_url") else []
            for group in ("outline", "formulas", "metrics", "figures", "result_tables"):
                citations.extend(entry["source_url"] for entry in evidence.get(group, []))
            if not all(related_citation(cite, item.url) for cite in citations):
                raise ValueError(f"Unapproved technical evidence link for {key}")
            context = " ".join(item.paragraphs[1:])
            prose = " ".join((item.title, *item.paragraphs))
            tags = evidence.get("tags") or [tag for tag, term in TAG_PATTERNS.items() if re.search(term, prose, re.I)]
            record = {
                "id": key, "title": item.title, "date": edition.day.isoformat(), "edition": edition.slug,
                "publisher": item.publisher, "original_url": item.url,
                "permalink": f"{edition.slug}/#item-{key}", "summary": item.paragraphs[0],
                "analysis": evidence.get("analysis") or context, "analysis_url": evidence.get("analysis_url", ""),
                "outline": outline, "tags": tags, "formulas": evidence.get("formulas", []),
                "metrics": evidence.get("metrics", []), "figures": evidence.get("figures", []),
                "result_tables": evidence.get("result_tables", []),
            }
            if item.method == "editorial review":
                record["editorial_review"] = True
            if item.venue:
                record.update(source_type="conference", venue=item.venue, venue_year=item.venue_year)
            if item.publisher == "WeChat":
                record["source_type"] = "wechat"
                card_url = source_card_url(root, item.card, key)
                if card_url:
                    record["source_card_url"] = card_url
                account = by_biz.get(wechat.article_biz(item.url))
                if account:
                    record.update(source_id=account["id"], publisher=account["name"], account_name=account["account"])
            if item.published_date:
                record["published_date"] = item.published_date
            if context and context != record["analysis"]:
                record["editorial_context"] = context
            if record["metrics"]:
                record["metric_provenance"] = "source-reported"
            if has_reviews and edition.slug == record["date"]:
                review = review_for(root, edition.slug, key, item.url)
                if review and item.method not in FALLBACK_METHODS:
                    raise ValueError(f"Only fallback entries can receive a review ({edition.slug}, {key})")
                if review and review["headline"] != item.title:
                    raise ValueError(f"Review does not match the archived title ({edition.slug}, {key})")
                if review:
                    record["review"] = {k: v for k, v in review.items() if k != "headline"}
                    if review.get("metrics"):
                        record["review"]["metric_provenance"] = "source-reported"
            appearances.setdefault(key, []).append({k: record[k] for k in ("edition", "original_url", "permalink")})
            records.append(record)
    for r in records:
        r["appearances"] = appearances[r["id"]]
    return records


def source_settings(root):
    """Project the public parts of the checkout's subscription and topic settings."""
    def load(name, default):
        path = root / "config" / name
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError("Source settings must be regular files")
        if not path.exists():  # Standalone previews can contain only digest Markdown.
            return default
        if not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_size > 256_000:
            raise ValueError("Invalid source settings file")
        return json.loads(path.read_text(encoding="utf-8"))

    feeds = load("feeds.json", [])
    settings = load("interests.json", {})
    accounts = [{k: f[k] for k in ("id", "name", "account", "biz")} for f in feeds if f.get("type") == "wechat"]
    arxiv = next((f["url"] for f in feeds if f["id"] == "arxiv"), "")
    categories = [c for c in urlsplit(arxiv).path.rsplit("/", 1)[-1].split("+")
                  if re.fullmatch(r"[a-z-]+(?:\.[A-Za-z-]+)?", c)]
    return {"arxiv_categories": categories, "lookback_days": settings.get("lookback_days"),
            "topics": settings.get("topics", {}), "wechat_accounts": accounts}


def public_index(root, *, editions=None):
    """Return the same safe, searchable public projection used by the static site."""
    root = root.resolve(strict=True)
    editions = read_editions(root) if editions is None else editions
    reviews = [{"edition": e.slug, "start_date": e.window_start.isoformat(), "end_date": e.day.isoformat(),
                "scope": list(e.scope), "arxiv_queries": [{"label": label, "query": q} for label, q in e.arxiv_queries],
                "highlights": [{"text": text, "permalink": f"{e.slug}/#item-{key}"}
                                                 for text, key in e.highlights]}
               for e in editions if e.window_start]
    settings = source_settings(root)
    catalog = conferences.load(root)
    if catalog:
        settings["conferences"] = catalog
    index = {"schema_version": 1, "items": make_records(root, editions, settings["wechat_accounts"]),
             "retrospectives": reviews, "sources": settings}
    study = conference_study.load(root)
    if study:
        index["study"] = study
    index["current"] = {
        key: {"edition": row["edition"], "permalink": row["permalink"], "reviewed": reviewed(row),
              "reading": "review" if "review" in row else "record"}
        for key, row in current_records(index["items"] + index.get("study", {}).get("papers", [])).items()
    }
    return index


def link(label, url):
    return f'<a href="{html.escape(url, quote=True)}" rel="external noreferrer">{html.escape(label)}</a>'


def bar_comparisons(metrics):
    pairs = []
    for m in metrics:
        if not m.get("baseline") or not m.get("conditions"):
            continue
        value, unit = m["value"], m["unit"]
        ratio = unit.casefold() in {"×", "x", "times"}
        baseline = m.get("baseline_value", 1 if ratio else None)
        if baseline is None or min(baseline, value) < 0 or max(baseline, value) == 0:
            continue
        top = max(baseline, value)
        bars = []
        for label, reading in (("Baseline", baseline), ("Reported", value)):
            bars.append(f'<span>{label}</span><meter class="{label.lower()}" min="0" max="{top}" '
                        f'value="{reading}" aria-hidden="true"></meter><span>{reading} {html.escape(unit)}</span>')
        context = ""
        if sum(other["label"] == m["label"] for other in metrics) > 1:
            context = f'<p class="chart-scale">{html.escape(m["conditions"])}</p>'
        pairs.append(f'<p class="measure-title">{html.escape(m["label"])}</p>{context}<div class="pair">{"".join(bars)}</div>')
    if not pairs:
        return ""
    return ('<figure class="chart"><figcaption>Baseline and reported measurements</figcaption>'
            '<div class="chart-scale">Each pair starts at zero and uses its own scale.</div>' + "".join(pairs) + '</figure>')


def metric_table(metrics):
    if not metrics:
        return ""
    cells = []
    for metric in metrics:
        value, unit = metric["value"], metric["unit"]
        measure = html.escape(str(value) + " " + unit)
        baseline = metric["baseline"]
        if "baseline_value" in metric:
            baseline = f'{metric["baseline_value"]} {unit} · {baseline}'
        cells.append(f'<tr><th scope="row">{link(metric["label"], metric["source_url"])}</th><td data-label="Value">{measure}</td>'
                     f'<td data-label="Baseline">{html.escape(baseline)}</td><td data-label="Conditions">{html.escape(metric["conditions"])}</td></tr>')
    return ('<div class="table-wrap"><table class="metric-table" role="table"><caption>Source-reported measurements</caption><thead><tr>'
            '<th scope="col">Metric</th><th scope="col">Value</th><th scope="col">Baseline</th>'
            '<th scope="col">Conditions</th></tr></thead><tbody>' + "".join(cells) + '</tbody></table></div>')


def technical_html(record):
    out = []
    if record.get("formulas"):
        out.append("<h3>Formulas</h3>")
        for f in record["formulas"]:
            out.append(f'<figure><figcaption>{link(f["label"], f["source_url"])}</figcaption>'
                       f'{formula_html(f)}<p>{html.escape(f["context"])}</p></figure>')
    out.append(metric_table(record.get("metrics", [])))
    for table in record.get("result_tables", []):
        heads = "".join(f'<th scope="col">{html.escape(c)}</th>' for c in table["columns"])
        rows = []
        for cells in table["rows"]:
            rows.append("<tr>" + "".join(f'<td>{html.escape(c)}</td>' for c in cells) + "</tr>")
        caption = link(table["label"] + " (excerpt)", table["source_url"])
        out.append(f'<div class="table-wrap"><table><caption>{caption}</caption><thead><tr>{heads}'
                   f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    if record.get("figures"):
        out.append("<h3>Figures in the source</h3><ul>")
        for fig in record["figures"]:
            out.append(f'<li>{link(fig["label"], fig["source_url"])} — {html.escape(fig["description"])}</li>')
        out.append("</ul>")
    return "".join(out)


def document(title, prefix, content, *, section="Daily Update", script=None, study=False):
    tabs = [("Daily Update", "./"), ("Search", "search/")]
    if study:
        tabs.append(("Conference Study", "study/"))
    tabs.extend([("Info", "info/"), ("JSON Index", "index.json")])
    links = []
    for name, path in tabs:
        active = ' aria-current="page"' if name == section else ""
        links.append(f'<a href="{prefix}{path}"{active}>{name}</a>')
    script_tag = f'<script defer src="{prefix}{script}"></script>' if script else ""
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; base-uri 'none'; form-action 'none'">
<title>{html.escape(title)} · AI Infra News</title><link rel="stylesheet" href="{prefix}styles.css">
<link rel="alternate" type="application/json" title="Agent search index" href="{prefix}index.json">{script_tag}</head>
<body><a class="skip" href="#content">Skip to content</a><header class="mast"><div class="wrap">
<a class="brand" href="{prefix}./">AI Infra News</a><nav aria-label="Site">{"".join(links)}</nav></div></header>{content}</body></html>
'''


def article_body(r, prefix):
    esc = html.escape
    part = [f'<p>{esc(r["summary"])}</p>']
    if r.get("editorial_context"):
        part.append(f'<p>{esc(r["editorial_context"])}</p>')
    if r["analysis"]:
        if r["analysis_url"]:
            part.append(f'<h3>Technical analysis</h3><p>{esc(r["analysis"])} '
                        f'{link("Evidence", r["analysis_url"])}</p>')
        else:
            part.append(f'<p>{esc(r["analysis"])}</p>')
    if r.get("outline"):
        points = (f'<li><strong>{esc(p["heading"])}</strong> — {esc(p["body"])} '
                  f'{link("Source", p["source_url"])}</li>' for p in r["outline"])
        part.append('<h3>Technical outline</h3><ul class="outline">' + "".join(points) + '</ul>')
    part.append(bar_comparisons(r.get("metrics", [])))
    part.append(technical_html(r))
    if r.get("tags"):
        tags = "".join(f'<li><a href="{prefix}search/?q={quote(t, safe="")}">{esc(t)}</a></li>' for t in r["tags"])
        part.append(f'<ul class="tags" aria-label="Topics">{tags}</ul>')
    return "".join(part)


def article_count(edition):
    count = len(edition.items)
    return f'{count} article{"s" if count != 1 else ""}'


def daily_update(editions, by_edition, current, study):
    """Index the actual publication days, keeping original issues and reviewed readings distinct."""
    daily = [e for e in editions if e.is_daily]
    specials = [e for e in editions if not e.is_daily]
    months = {}
    for e in daily:
        months.setdefault(e.day.strftime("%Y-%m"), []).append(e)
    out = ['<main id="content" class="wrap daily"><div class="daily-title"><h1>Daily Update</h1>']
    if daily:
        out.append(f'<a href="{daily[0].slug}/">Latest digest →</a>')
    out.append('</div>')
    if len(months) > 1:
        out.append('<nav class="months" aria-label="Jump to month">')
        for month, issues in months.items():
            out.append(f'<a href="#month-{month}">{issues[0].day:%b %Y}</a>')
        out.append('</nav>')

    # Home bookmarks use a source ID. Only the newest appearance should own that anchor.
    seen = set()
    for month, issues in months.items():
        out.append(f'<div id="month-{month}">')
        for e in issues:
            out.append(f'<section class="day" id="day-{e.slug}"><header>'
                       f'<h2><a href="{e.slug}/"><time datetime="{e.slug}">{e.label}</time></a></h2>'
                       f'<div class="meta">{e.day:%A} · {article_count(e)}</div>'
                       f'<a class="read-day" href="{e.slug}/" aria-label="Read digest for {e.label}">Read digest →</a></header><ul>')
            for entry in by_edition[e.slug]:
                key = entry["id"]
                if key in seen:
                    out.append(f'<li><a href="{entry["permalink"]}">{html.escape(entry["title"])}</a>'
                               '<div class="meta">Earlier appearance</div></li>')
                    continue
                seen.add(key)
                best = current[key]
                reading = best.get("review", best)
                publisher = best.get("publisher") or best["venue"]
                status = "" if reviewed(best) else " · No technical review recorded"
                summary = reading.get("summary") or reading["problem"]
                out.append(f'<li id="item-{key}"><a class="headline" href="{best["permalink"]}">'
                           f'{html.escape(best["title"])}</a><details class="preview">'
                           f'<summary><span>{html.escape(publisher)}{status}</span>Summary</summary>'
                           f'<p>{html.escape(summary)}</p></details>')
                if len(entry["appearances"]) > 1 or best.get("source_type") == "study":
                    out.append(f'<a class="meta" href="search/?q={key}&amp;edition=all">Version history</a>')
                if best is not entry:
                    out.append(f'<div class="meta">Showing {html.escape(best["edition"])} · '
                               f'<a href="{entry["permalink"]}">Read the entry from this issue</a></div>')
                out.append('</li>')
            out.append('</ul></section>')
        out.append('</div>')
    if specials:
        out.append('<section class="special" id="special"><h2>Special issues</h2><ul>')
        for e in specials:
            out.append(f'<li><a href="{e.slug}/">{html.escape(e.label)}</a>'
                       f' <span class="meta">· {article_count(e)}</span></li>')
            for entry in by_edition[e.slug]:
                key = entry["id"]
                if key not in seen:
                    seen.add(key)
                    out.append(f'<li class="past-item" id="item-{key}">'
                               f'<a href="{current[key]["permalink"]}">Open article</a></li>')
        out.append('</ul></section>')
    out.append('</main>')
    return document("Daily Update", "", "".join(out), study=study)


def date_navigation(edition, daily):
    """Move between published issues, even across gaps or month boundaries."""
    anchor = "day-" + edition.slug if edition.is_daily else "special"
    links = [f'<a href="../#{anchor}">All dates</a>']
    i = daily.index(edition.slug) if edition.is_daily else None
    if i is not None:
        if i + 1 < len(daily):
            older = daily[i + 1]
            links.insert(0, f'<a rel="prev" href="../{older}/">← {older}</a>')
        if i:
            newer = daily[i - 1]
            links.append(f'<a rel="next" href="../{newer}/">{newer} →</a>')
    if daily and (i is None or i > 1):
        links.append(f'<a href="../{daily[0]}/">Latest</a>')
    return '<nav class="date-nav" aria-label="Daily navigation">' + "".join(links) + '</nav>'


def page(edition, items, daily, current, study=False):
    prefix = "../"
    esc = html.escape
    articles, toc = [], []
    for r in items:
        best = current[r["id"]]
        anchor = "item-" + r["id"]
        title = esc(r["title"])
        toc.append(f'<li><a href="#{anchor}">{title}</a></li>')
        published = f' · Published {esc(r["published_date"])}' if "published_date" in r else ""
        publisher = r.get("publisher") or r["venue"]
        part = [f'<article id="{anchor}"><h2><a href="{prefix}{r["permalink"]}">{title}</a></h2>',
                f'<p class="source">{link(publisher, r["original_url"])}{published}</p>']
        if best is not r:
            part.append(f'<p class="meta">Archived entry · <a href="../{best["permalink"]}">'
                        f'Current reading ({esc(best["edition"])})</a></p>')
        if not reviewed(r):
            part.append('<p class="meta">No technical review recorded</p>')
        if len(r["appearances"]) > 1 or best.get("source_type") == "study":
            part.append(f'<p class="meta"><a href="{prefix}search/?q={r["id"]}&amp;edition=all">'
                        'Version history</a></p>')
        review = r.get("review")
        if review:
            reviewed_date = esc(review["reviewed_on"])
            part.append(f'<p class="meta">Technical review · <time datetime="{reviewed_date}">{reviewed_date}</time></p>')
            if review.get("changes"):
                part.append(f'<p>{esc(review["changes"])}</p>')
            part.append(article_body({"tags": r["tags"], **review}, prefix))
            part.append(f'<details class="original"><summary>Original edition · {esc(r["date"])}</summary>')
        part.append(article_body(r, prefix))
        if review:
            part.append("</details>")
        articles.append("".join(part) + "</article>")
    intro = ""
    if edition.window_start:
        bullets = "".join(f'<li><a href="#item-{key}">{esc(label)}</a></li>' for label, key in edition.highlights)
        scope = "".join(f"<p>{esc(note)}</p>" for note in edition.scope)
        intro = (f'<h2>Findings</h2><ul>{bullets}</ul>' if bullets else "") + f'<h2>Coverage</h2>{scope}'
    contents = (f'<div class="wrap doc"><aside class="side" id="edition-nav">'
                f'<nav aria-label="On this page"><h2>On this page</h2>'
                f'<ul>{"".join(toc)}</ul></nav></aside><main id="content">{date_navigation(edition, daily)}'
                f'<h1>{esc(edition.label)}</h1><a class="mobile-nav" href="#edition-nav">On this page ↓</a>'
                f'{intro}{"".join(articles)}</main></div>')
    return document(edition.label, prefix, contents, study=study)


def conference_entries(records):
    """Map catalog papers to the preferred digest occurrence."""
    return {r["original_url"]: r["permalink"] for r in current_records(records).values()
            if r.get("source_type") == "conference"}


def catalog_search(papers, entries):
    rows = []
    for paper in sorted(papers, key=lambda p: (-p["year"], p["venue"].casefold(), p["title"].casefold())):
        if paper["url"] in entries:
            continue
        meta = " · ".join([f'{paper["venue"]} {paper["year"]}', *paper["topics"]])
        terms = html.escape((paper["title"] + " " + meta).lower(), quote=True)
        rows.append(f'<li data-terms="{terms}">{link(paper["title"], paper["url"])}'
                    f'<div class="meta">{html.escape(meta)}</div></li>')
    if not rows:
        return ""
    return ('<details id="catalog" class="catalog"><summary>Conference titles · '
            f'<span id="paper-count" aria-live="polite">{len(rows)}</span></summary>'
            '<p class="meta">Catalog matches include titles and topic tags only. Links open the paper record. '
            '<a href="../info/#conferences">Browse by venue and year</a></p>'
            f'<ol>{"".join(rows)}</ol></details>')


def search_page(records, papers=(), study=None, *, current=None, editions=()):
    if current is None:
        current = current_records(records + (study["papers"] if study else []))
    rows = []
    visible = 0
    for r in records:
        *terms, archive = search_fields(r, history=True)
        terms = html.escape(" ".join(terms).lower(), quote=True)
        extra = f' data-archive="{html.escape(archive.lower(), quote=True)}"' if archive else ""
        hint = ('<div class="meta history-match" hidden>Match in the original text or change log. '
                'Open the article to compare versions.</div>' if archive else "")
        archived = current[r["id"]] is not r
        if archived:
            extra += ' data-archived hidden'
        else:
            visible += 1
        reading = r.get("review", r)
        labels = [r["edition"], r["publisher"]]
        if r.get("published_date"):
            labels.append("Published " + r["published_date"])
        if archived:
            labels.append("Archived")
        if "review" in r:
            labels.append("Reviewed " + reading["reviewed_on"])
        elif not reviewed(r):
            labels.append("No technical review recorded")
        meta = html.escape(" · ".join(labels + reading.get("tags", r["tags"])))
        rows.append(f'<li data-terms="{terms}" data-edition="{r["edition"]}"{extra}>'
                    f'<h2><a href="../{r["permalink"]}">{html.escape(r["title"])}</a>'
                    f'</h2><div class="meta">{meta}</div>{hint}<p>{html.escape(reading["summary"])}</p></li>')
    covered = conference_entries(records)
    notes = conference_study.search_results(study, search_fields, current)
    if study:
        covered.update({p["original_url"]: p["permalink"] for p in study["papers"]})
    catalog = catalog_search(papers, covered)
    options = "".join(f'<option value="{e.slug}">{html.escape(e.label)}</option>' for e in editions)
    content = ('<main id="content" class="wrap search"><h1>Search the archive</h1><label for="query">'
               'Search by topic, venue, hardware, metric or formula</label><input id="query" type="search" '
               'autocomplete="off"><div class="scope" hidden><label for="edition">Scope</label>'
               '<select id="edition"><option value="">Latest per source · reviewed first</option>'
               f'<option value="all">All versions</option><optgroup label="Dated issues">{options}</optgroup>'
               '</select><a id="issue" hidden>Open digest</a></div><p class="count" id="matches" aria-live="polite">'
               f'{visible} digest entries</p>{notes}{catalog}<ul class="results">{"".join(rows)}</ul></main>')
    return document("Search", "../", content, script="search.js", section="Search", study=study)


def conference_section(catalog, entries, notes=None):
    by_venue = {}
    for paper in catalog["papers"]:
        by_venue.setdefault(paper["venue"], {}).setdefault(paper["year"], []).append(paper)
    screened = sum(venue["scanned"] for venue in catalog["venues"])
    out = ['<section id="conferences"><h2>Conference papers</h2>',
           f'<p>The catalog lists {len(catalog["papers"]):,} title matches across {len(catalog["venues"])} venues. '
           f'The latest scan on <time>{html.escape(catalog["as_of"])}</time> screened {screened:,} records. '
           'Years refer to conference editions. Papers covered in a digest include a link to the entry. '
           '<a href="../search/">Search the titles</a></p>']
    for venue in catalog["venues"]:
        years = by_venue.get(venue["name"], {})
        matches = sum(map(len, years.values()))
        out.append(f'<details class="catalog"><summary>{html.escape(venue["name"])} '
                   f'<span>· {matches:,} matched · {venue["scanned"]:,} screened</span></summary>'
                   f'<p>{link("DBLP venue index", venue["url"])}</p>')
        for year in sorted(years, reverse=True):
            out.append(f'<h3>{year} ({len(years[year])})</h3><ol>')
            for paper in sorted(years[year], key=lambda p: p["title"].casefold()):
                permalink = entries.get(paper["url"])
                entry = f' · <a href="../{html.escape(permalink)}">Digest entry</a>' if permalink else ""
                if notes and paper["url"] in notes:
                    study = notes[paper["url"]]
                    entry += f' · <a href="../{study["permalink"]}">{conference_study.LABELS[study["coverage"]]} note</a>'
                out.append(f'<li>{link(paper["title"], paper["url"])}{entry}</li>')
            out.append('</ol>')
        out.append('</details>')
    return "".join(out) + "</section>"


def info_page(index):
    esc = html.escape
    settings = index["sources"]
    catalog = settings.get("conferences")
    jump = ' · <a href="#conferences">Conference papers</a>' if catalog else ""
    categories = ", ".join(f'<code>{esc(c)}</code>' for c in settings["arxiv_categories"])
    content = ['<main id="content" class="wrap search info"><h1>Sources and selection</h1>',
               f'<p><a href="#arxiv">arXiv keywords</a> · <a href="#wechat">WeChat articles</a>{jump}</p>',
               '<section id="arxiv"><h2>arXiv subscriptions and keywords</h2>']
    if categories:
        content.append(f'<p>Daily arXiv RSS subscriptions: {categories}.</p>')
    if settings["lookback_days"] is not None:
        content.append(f'<p>The selector checks the past {int(settings["lookback_days"])} Shanghai calendar days. '
                       'It ranks recent feed entries by topic matches in the title, description and source identifier. '
                       'Title matches carry more weight.</p>')
    for topic, terms in settings["topics"].items():
        content.append(f'<h3>{esc(topic)}</h3><p>' + " · ".join(esc(term) for term in terms) + '</p>')
    for review in index["retrospectives"]:
        if review["arxiv_queries"]:
            content.append(f'<h3>Historical queries · {esc(review["start_date"])} to {esc(review["end_date"])}</h3>')
            content.append('<p>These arXiv API searches were used for this retrospective. The submission times are UTC.</p>')
            for query in review["arxiv_queries"]:
                content.append(f'<p>{esc(query["label"])}</p><pre><code>{esc(query["query"])}</code></pre>')
    content.append('</section><section id="wechat"><h2>WeChat articles</h2>'
                   '<p>Selected articles, newest first within each account. Dates are publication dates in Shanghai. '
                   'Source cards provide English notes and links to publicly readable copies when available.</p>')
    articles = [r for r in current_records(index["items"]).values() if r.get("source_type") == "wechat"]
    accounts = list(settings["wechat_accounts"])
    if any(not r.get("source_id") for r in articles):
        accounts.append({"id": None, "name": "Other WeChat articles", "account": ""})
    for account in accounts:
        title = " · ".join(esc(s) for s in dict.fromkeys((account["name"], account["account"])) if s)
        content.append(f'<h3>{title}</h3>')
        group = sorted((r for r in articles if r.get("source_id") == account["id"]),
                       key=lambda r: (r.get("published_date", ""), r["date"]), reverse=True)
        if not group:
            content.append('<p>No archived articles yet.</p>')
            continue
        content.append('<ul>')
        for r in group:
            day = esc(r.get("published_date") or ("Edition " + r["date"]))
            card = ' · ' + link("Source card", r["source_card_url"]) if "source_card_url" in r else ""
            content.append(f'<li><time>{day}</time> · <a href="../{esc(r["permalink"])}">{esc(r["title"])}</a>'
                           f' · {link("WeChat original", r["original_url"])}{card}</li>')
        content.append('</ul>')
    content.append('</section>')
    if catalog:
        notes = {p["original_url"]: p for p in index.get("study", {}).get("papers", [])}
        content.append(conference_section(catalog, conference_entries(index["items"]), notes))
    content.append('</main>')
    return document("Info", "../", "".join(content), section="Info", study="study" in index)


def inside(path, parent):
    return path != parent and path.is_relative_to(parent)


def build(root, output):
    root = root.resolve(strict=True)
    requested = output.absolute()
    if ".." in requested.parts:
        raise ValueError("Output cannot use parent traversal")
    output = requested.resolve()
    temporary = [Path(tempfile.gettempdir()).absolute()]
    if os.environ.get("RUNNER_TEMP"):
        temporary.append(Path(os.environ["RUNNER_TEMP"]).absolute())
    if requested == root / ".state/pages":
        base = root
    else:
        bases = temporary + [p.resolve() for p in temporary]
        base = next((p for p in bases if inside(requested, p)), None)
        if base is None or output.is_relative_to(root) or root.is_relative_to(output) or requested.is_relative_to(root):
            raise ValueError("Use a new or empty directory under system temp, RUNNER_TEMP, or .state/pages")
    cursor = base
    for part in requested.relative_to(base).parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError("Output path cannot contain a symlink")
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Output must be empty; no files were replaced")
    editions = read_editions(root, lambda message: print(f"pages: {message}", file=sys.stderr))
    index = public_index(root, editions=editions)
    records = index["items"]
    by_edition = {e.slug: [] for e in editions}
    for record in records:
        by_edition[record["edition"]].append(record)
    daily = [e.slug for e in editions if e.is_daily]
    current = current_records(records + index.get("study", {}).get("papers", []))
    files = {
        "info/index.html": info_page(index),
        "index.html": daily_update(editions, by_edition, current, "study" in index),
        "index.json": json.dumps(index, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
        "styles.css": CSS + "\n",
        "search.js": Path(__file__).with_name("search.js").read_text(encoding="utf-8"),
        "search/index.html": search_page(records, index["sources"].get("conferences", {}).get("papers", []),
                                         index.get("study"), current=current, editions=editions),
    }
    files.update({f"{e.slug}/index.html": page(e, by_edition[e.slug], daily, current, "study" in index)
                  for e in editions})
    if index.get("study"):
        files["styles.css"] += conference_study.STUDY_CSS
        files["study.js"] = Path(__file__).with_name("study.js").read_text(encoding="utf-8")
        files.update(conference_study.render(index["study"], document, current))
    output.mkdir(parents=True, exist_ok=True)
    for name, contents in files.items():
        path = output / name
        if "/" in name:
            path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as handle:
            handle.write(contents)
    return len(editions), sum(len(e.items) for e in editions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        n, count = build(args.root, args.output)
    except (ValueError, OSError) as exc:
        sys.exit(f"pages: {exc}")
    print(f"Rendered {n} public English editions containing {count} source-linked items.")
