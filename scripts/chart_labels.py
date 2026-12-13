"""Supplement vLLM Blog passages with accessible measurements from static charts."""

import re
import time
from html.parser import HTMLParser
from itertools import zip_longest
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.request import Request

if __package__:
    from . import article_passages
    from .public_text import plain
else:
    import article_passages
    from public_text import plain


MAX_FRAMES = 4
MAX_BYTES = 128 * 1024  # Per chart, including any inline scripts (never executed).
MAX_SECONDS = 16
MAX_CHARS = 2304


class _Frames(article_passages._Article):
    """Associate embeds with the same article and heading as the prose selector."""

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        if tag != "iframe":
            return
        _, area, skip, _ = self.stack[-1]
        if not area or skip or area["excluded"] or not area["sections"]:
            return
        section = area["sections"][-1]
        attrs = dict(attrs)
        if attrs.get("src") and "srcdoc" not in attrs:
            area.setdefault("frames", []).append((section, attrs["src"], attrs.get("title") or ""))


class _Labels(HTMLParser):
    def __init__(self):
        super().__init__()
        self.labels = []

    def handle_starttag(self, tag, attrs):
        if tag == "svg":
            label = " ".join((dict(attrs).get("aria-label") or "").split())
            if 12 <= len(label) <= 640 and re.search(r"\d", label):
                self.labels.append(label)


def _read(opener, target, deadline):
    request = Request(target, headers={"User-Agent": "ai_infra_news/1.0", "Accept": "text/html"})
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return ""
    with opener.open(request, timeout=min(5, remaining)) as response:
        if response.geturl() != target or response.headers.get_content_type() != "text/html":
            return ""
        data = bytearray()
        while len(data) <= MAX_BYTES and time.monotonic() < deadline:
            chunk = response.read1(MAX_BYTES + 1 - len(data))
            if not chunk:
                if time.monotonic() >= deadline:
                    return ""
                labels = _Labels()
                labels.feed(data.decode(response.headers.get_content_charset() or "utf-8"))
                labels.close()
                return max(labels.labels, key=len, default="")
            data.extend(chunk)
    return ""


def enrich(markup, url, passages):
    """Add bounded chart text to selected passages without changing their citations."""
    # Import here because editorial invokes this optional supplement.
    if __package__:
        from . import editorial
    else:
        import editorial

    if not passages or "<iframe" not in markup.lower():
        return passages
    try:
        url = urldefrag(url).url
        if not editorial.approved("vllm-blog", url):
            return passages
        article = _Frames(url)
        article.feed(markup)
        article.close()
        if not article.areas:
            return passages
        area = max(article.areas, key=lambda a: (a["rank"], sum(len(p) for s in a["sections"] for p in s.paragraphs)))
    except editorial.FAILING + (AssertionError,):
        return passages

    result = [dict(p) for p in passages]
    selected = {(p["source_url"], p["heading"]): p for p in result}
    # A chart must remain on this article's HTTPS origin, even across redirects.
    opener = editorial.build_opener(editorial.NoRedirect())
    deadline = time.monotonic() + MAX_SECONDS
    seen = set()
    used = sum(len(p["heading"]) + len(p["source_url"]) + len(p["text"]) for p in result)
    budget = min(MAX_CHARS, article_passages.MAX_CHARS - used)
    for section, src, title in area.get("frames", []):
        if budget <= 0 or len(seen) >= MAX_FRAMES or time.monotonic() >= deadline:
            break
        passage = selected.get((section.url, section.heading))
        if not passage or len(src) > 1024 or re.search(r"[\s\\@]", src):
            continue
        try:
            target = urldefrag(urljoin(url, src)).url
            parts = urlsplit(target)
            if (target in seen or not parts.path.endswith(".html") or
                    parts.hostname != urlsplit(url).hostname or not editorial.approved("vllm-blog", target)):
                continue
            seen.add(target)
            label = _read(opener, target, deadline)
        except editorial.FAILING + (LookupError, AssertionError):
            continue
        title = " ".join(title.split())
        if label and len(title) <= 160 and label not in passage["text"]:
            extra = (f"\nChart ({title}): " if title else "\nChart: ") + label
            if len(extra) <= budget:
                passage["text"] += extra
                budget -= len(extra)
    return result


# A chart's accessible description must state both the metric and the column order.
_ORDER = r"baseline vs\.? optimized"
_CHART = re.compile(rf"Chart \((.{{1,160}})\): ([^,:;]{{2,90}}), {_ORDER}: (.{{1,640}})", re.I)
_UNIT = r"(?:[mnuµμ]?s)"
_DECIMAL = r"[0-9]{1,9}(?:\.[0-9]{1,6})?"
_PAIR = re.compile(rf"([^:;]{{1,90}}) ({_DECIMAL})(?: ({_UNIT}))? vs\.? ({_DECIMAL}) ({_UNIT})"
                   rf"(?: \(({_DECIMAL})[×x]\))?\.?")


def _comparison_rows(match, url):
    title, measure, rows = match.groups()
    if not plain(title) or not plain(measure) or not re.search(r"\b(time|latency|duration)\b", measure, re.I):
        return
    # Keep the test setup in the iframe title together with each row's case.
    setup = re.sub(rf"^.*?, {_ORDER}, ", "", title, flags=re.I)
    setup = re.sub(rf", {_ORDER}(?: \({_UNIT}, lower is better\))?$", "", setup, flags=re.I)
    if re.search(r"\bvs\b|higher is better", setup, re.I):
        return
    units = set(re.findall(rf"\b{_UNIT}\b", title))
    for row in rows.split(";"):
        pair = _PAIR.fullmatch(row.strip())
        if not pair:
            continue
        case, baseline, base_unit, result, unit, ratio = pair.groups()
        if not plain(case) or re.search(r"\bvs\b", case, re.I):
            continue
        if (base_unit and base_unit != unit) or (units and units != {unit}):
            continue
        baseline, result = float(baseline), float(result)
        if min(baseline, result) <= 0:
            continue
        if ratio:
            # Verify the reported speedup to the precision printed in the chart.
            tolerance = 0.5 * 10 ** -len(ratio.partition(".")[2])
            if not float(ratio) or abs(baseline / result - float(ratio)) > tolerance + 1e-9:
                continue
        # Keep named components distinct when a chart compares several kernels.
        component = re.split(r" (?:at|on|with) ", case, maxsplit=1)[0]
        label = measure if re.search(r"\d", component) else f"{measure} ({component})"
        conditions = f"{setup}, {case}."
        if plain(label) and plain(conditions):
            yield {"label": label, "baseline": "Source chart baseline", "baseline_value": baseline,
                   "value": result, "unit": unit, "conditions": conditions, "source_url": url}


def comparisons(passages):
    """Select up to five verified timing pairs, sampling each metric before repeating it."""
    groups, rows = {}, []
    for passage in passages:
        for line in passage["text"].splitlines():
            match = _CHART.fullmatch(line)
            if match:
                for row in _comparison_rows(match, passage["source_url"]):
                    if row not in rows:
                        groups.setdefault(row["label"], []).append(len(rows))
                        rows.append(row)
    order = [i for batch in zip_longest(*groups.values()) for i in batch if i is not None]
    return [rows[i] for i in sorted(order[:5])]


def figures(passages):
    """Keep short publisher captions, including axis definitions and estimate warnings."""
    items = []
    for section in passages:
        for line in section["text"].splitlines():
            caption = re.fullmatch(r"(Figure \d+)[.:] (.{8,190})", line, re.I)
            chart = re.fullmatch(r"Chart \((.{1,160}?)\): (.+)", line)
            if caption:
                label, description = caption.groups()
            elif chart:
                label, description = section["heading"], chart[1]
                if re.search(r"\bestimate[ds]?\b", chart[2], re.I):
                    description = description.rstrip(".") + ". Some plotted values are estimates."
            else:
                continue
            if not plain(label) or not plain(description) or len(description.split()) > 32:
                continue
            entry = dict(label=label, description=description, source_url=section["source_url"])
            if entry not in items:
                items.append(entry)
            if len(items) == 6:
                return items
    return items
