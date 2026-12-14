"""Read a frozen, explicitly published conference study independently of the weekly catalog."""

from collections import Counter
from datetime import date
from functools import partial
from hashlib import sha256
from html import escape as esc
import json
import re
from urllib.parse import urlsplit

if __package__:
    from . import conferences
    from .source_card import metadata
    from .technical_evidence import check_url, evidence_id
else:
    import conferences
    from source_card import metadata
    from technical_evidence import check_url, evidence_id

MANIFEST = "config/conference-study.json"
TOPICS = ("LLM Serving", "KV Cache", "GPU Kernel", "Collective Communication",
          "Distributed Training", "Other Systems", "Adjacent Research")
LABELS = {"paper": "Paper", "slides": "Presentation only", "abstract": "Abstract only"}
SECTIONS = {"problem": "Bottleneck", "mechanism": "Mechanism",
            "result": "Reported evidence", "limits": "Limits", "check": "What to test"}
MODEL = "GPT-6.3 Astra Ultra"


def slug(topic):
    return topic.lower().replace(" ", "-")


def text(value):
    if (not isinstance(value, str) or not 1 <= len(value) <= 2400 or value.strip() != value
            or "@" in re.sub(r"\b(?:pass|ndcg|recall)@\d+\b", "", value, flags=re.I)
            or re.search(r"[\x00-\x1f<>]|https?:|www\.|javascript:|file:|[\u3400-\u9fff]", value, re.I)
            or not re.search("[a-zA-Z]", value)):
        raise ValueError("Expected plain English in a conference study")
    return value


def fingerprint(rows):
    """Pin membership and conference identities, even if the rolling catalog changes."""
    keys = sorted([r["venue"], r["venue_year"], r["title"], r["original_url"]] for r in rows)
    return sha256(json.dumps(keys, ensure_ascii=False).encode()).hexdigest()


def reference(url, kind, page):
    if kind == "abstract":
        return "Abstract", url
    label = "Slide" if kind == "slides" else "PDF page"
    return f"{label} {page}", url if url.lower().endswith(".pptx") else f"{url}#page={page}"


def citation(url, kind, page):
    label, link = reference(url, kind, page)
    return f"[{label}]({link})"


def card(path, stamp):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 24000:
        raise ValueError("Invalid study note")
    raw = path.read_text(encoding="utf-8")
    m = metadata(raw)
    required = {"id", "updated", "published", "source", "url", "coverage", "venue", "venue_year", "reviewed_on",
                "model", "topics", "version", "evidence_url", "sha256", "pages", "design_page", "result_page"}
    if set(m) != required or not all(isinstance(v, str) for v in m.values()):
        raise ValueError("Expected complete study metadata")
    url, source, kind = m["url"], m["evidence_url"], m["coverage"]
    key, venue, year = m["id"], m["venue"], int(m["venue_year"])
    if (not conferences.paper_url(url, venue, year) or evidence_id(url) != key
            or path.name != f"study-{key}.md" or kind not in LABELS or m["source"] != "proceedings"
            or m["updated"] != stamp + "T00:00:00+08:00" or m["reviewed_on"] != stamp or m["model"] != MODEL
            or not re.fullmatch("[0-9a-f]{64}", m["sha256"])):
        raise ValueError(f"Study metadata mismatch in {path.name}")
    check_url(source)
    parts = urlsplit(source)
    if (parts.scheme != "https" or parts.fragment or re.search(r'[<>"\s]', source)
            or (parts.query and source != url and not (
                parts.hostname == "api.semanticscholar.org" and
                parts.query == "fields=title,externalIds,openAccessPdf,abstract"))):
        raise ValueError(f"Unexpected study link in {path.name}")
    tags = m["topics"].split(" | ")
    if not 1 <= len(tags) <= 3 or len(set(tags)) != len(tags) or not set(tags).issubset(TOPICS):
        raise ValueError("Unknown or repeated study topic")
    pages = int(m["pages"])
    loc = {name: int(m[name]) for name in ("design_page", "result_page")}
    if not (1 <= min(loc.values()) <= max(loc.values()) <= pages <= 2000) or kind == "abstract" and pages != 1:
        raise ValueError("Invalid evidence page")
    blocks = raw.split("\n---\n", 1)[1].strip().split("\n\n")
    if len(blocks) != 2 + 2 * len(SECTIONS) or not blocks[0].startswith("# "):
        raise ValueError(f"Unexpected study sections in {path.name}")
    title = text(blocks[0][2:])
    version = text(m["version"])
    if blocks[1] != f"[{venue} {year}]({url}) · [{version}]({source})":
        raise ValueError("Study source mismatch")
    fields = {}
    for i, (field, heading) in enumerate(SECTIONS.items()):
        if blocks[2 + 2*i] != "## " + heading:
            raise ValueError("Missing study section " + heading)
        body = blocks[3 + 2*i]
        if field in ("mechanism", "result"):
            suffix = " " + citation(source, kind, loc["design_page" if field == "mechanism" else "result_page"])
            if not body.endswith(suffix):
                raise ValueError("Study page link mismatch")
            body = body[:-len(suffix)]
        fields[field] = text(body)
    return dict(id=key, title=title, venue=venue, venue_year=year, original_url=url,
                date=stamp, edition="study-" + stamp, source_type="study", tags=tags,
                coverage=kind, version=version, evidence_url=source, sha256=m["sha256"],
                source_card_url=f"https://github.com/lauthu/ai_infra_news/blob/main/sources/{stamp[:7]}/{path.name}",
                pages=pages, permalink=f"study/{key}/", **loc, **fields)


def load(root):
    file = root / MANIFEST
    if file.is_symlink() or file.parent.is_symlink():
        raise ValueError("Expected a regular conference study manifest")
    if not file.exists():
        return None
    cfg = json.loads(file.read_text(encoding="utf-8"))
    stamp = date.fromisoformat(cfg["reviewed_on"]).isoformat()
    folder = root / "sources" / stamp[:7]
    if folder.is_symlink() or folder.parent.is_symlink():
        raise ValueError("Unexpected study directory")
    rows = [card(p, stamp) for p in sorted(folder.glob("study-*.md"))]
    by_id = {r["id"]: r for r in rows}
    if not rows or len(rows) != cfg["count"] or len(by_id) != len(rows) or fingerprint(rows) != cfg["scope_sha256"]:
        raise ValueError("Study membership differs from the reviewed snapshot")
    guides = {}
    if set(cfg["guides"]) != set(TOPICS):
        raise ValueError("Incomplete topic guide set")
    for topic in TOPICS:
        group = cfg["guides"][topic]
        points = []
        for entry in group["comparisons"]:
            keys = entry["papers"]
            if (not 2 <= len(keys) <= 6 or len(set(keys)) != len(keys)
                    or any(k not in by_id or by_id[k]["coverage"] != "paper" for k in keys)):
                raise ValueError(f"Expected distinct papers for {topic}")
            points.append(dict(focus=text(entry["focus"]), finding=text(entry["finding"]), papers=keys))
        if not points:
            raise ValueError("Missing study comparison")
        guides[topic] = dict(question=text(group["question"]), summary=text(group["summary"]),
                             comparisons=points, test=text(group["test"]), permalink=f"study/{slug(topic)}/")
    return dict(reviewed_on=stamp, model=MODEL, scope_sha256=cfg["scope_sha256"], guides=guides, papers=rows)


def counts(rows):
    return Counter(p["coverage"] for p in rows)


STUDY_CSS = """
.study-index{max-width:66rem;margin-block:1.5rem}
.study-index h1{font-size:1.65rem;margin-bottom:.4rem}
.study-index summary{cursor:pointer;color:var(--link)}
.study-index nav{display:flex;flex-wrap:wrap;gap:.15rem .9rem;margin:.4rem 0}
#study-filters{display:grid;grid-template-columns:1.65fr 1.4fr .7fr 1.15fr 1.4fr;gap:.65rem;margin-top:1rem}
#study-filters label{min-width:0;font-size:.9rem;font-weight:600}
#study-filters select,#study-filters input{display:block;width:100%;height:2.55rem;margin-top:.2rem;
font:400 1rem system-ui,sans-serif;padding:.35rem;border:1px solid #79848d;border-radius:.2rem;background:var(--bg);color:var(--fg)}
.study-status{display:flex;align-items:center;justify-content:space-between;gap:.5rem;margin:.5rem 0}
#clear-filters{font:inherit;color:var(--link);text-decoration:underline;text-underline-offset:.16em;
border:0;background:none;padding:.35rem 0;cursor:pointer}
#clear-filters:disabled{color:var(--muted);text-decoration:none;cursor:default}
#study-papers li{display:grid;grid-template-columns:9rem minmax(0,1fr);gap:0 1rem;padding:.7rem 0}
#study-papers strong{font-size:.9rem;font-weight:600}
#study-papers .meta{grid-column:2}
@media(max-width:58rem){#study-filters{grid-template-columns:1.6fr 1.4fr .7fr 1.2fr}
#study-filters label:last-child{grid-column:1/-1}#study-filters input{max-width:none}}
@media(max-width:44rem){#study-filters{grid-template-columns:repeat(2,minmax(0,1fr))}
#study-papers li{display:block}#study-papers strong,#study-papers .meta{display:block}}
@media(max-width:32rem){#study-filters label:nth-child(-n+2){grid-column:1/-1}}
"""


def selector(key, label, default, options):
    values = ''.join(f'<option value="{esc(value)}">{esc(name)}</option>' for value, name in options)
    return (f'<label for="{key}">{label}<select id="{key}">'
            f'<option value="">{default}</option>{values}</select></label>')


def overview(study):
    rows = study["papers"]
    totals = counts(rows)
    venues = sorted({p["venue"] for p in rows}, key=str.casefold)
    years = sorted({p["venue_year"] for p in rows}, reverse=True)
    guides = ''.join(f'<a href="../{guide["permalink"]}">{topic}</a>'
                     for topic, guide in study["guides"].items())
    parts = ['<main class="wrap study-index" id="content"><h1>Conference study</h1>',
             f'<nav class="meta" aria-label="Topic guides"><strong>Guides</strong>{guides}</nav>',
             '<details class="meta"><summary>Review scope and evidence</summary>',
             f'<p>Reviewed {study["reviewed_on"]} with {study["model"]}. '
             f'{totals["paper"]} notes use proceedings papers or public manuscripts, '
             f'{totals["slides"]} use conference presentations and {totals["abstract"]} use abstracts alone. '
             'Guide comparisons use paper texts only. Measurements come from the authors and have not '
             'been independently reproduced. Some proceedings include workshops, tutorials, posters '
             'and artifact reports.</p><p>Filters match both primary and related topics. '
             '<a href="../search/">Search the notes</a> · <a href="../info/#conferences">Weekly catalog</a></p></details>',
             '<div id="study-filters" role="search" aria-label="Conference papers" hidden>',
             selector("topic", "Topic", "All topics", ((slug(t), t) for t in TOPICS)),
             selector("conference", "Conference", "All conferences", ((v, v) for v in venues)),
             selector("year", "Year", "All", ((str(y), str(y)) for y in years)),
             selector("coverage", "Evidence", "All evidence", LABELS.items()),
             '<label for="q">Title<input id="q" type="search" placeholder="Title keywords"></label></div>',
             f'<div class="study-status meta"><span id="study-count" role="status">{len(rows)} papers</span>',
             '<button id="clear-filters" type="button" hidden>Clear filters</button></div>',
             '<p id="study-empty" hidden>No papers match these filters. Try another topic or conference.</p>',
             '<ul id="study-papers" class="results">']
    for p in sorted(rows, key=lambda p: (-p["venue_year"], p["venue"].casefold(), p["title"].casefold())):
        tags = " ".join(map(slug, p["tags"]))
        venue = esc(p["venue"])
        parts.append(f'<li data-topics="{tags}" data-conference="{venue}" '
                     f'data-year="{p["venue_year"]}" data-coverage="{p["coverage"]}">'
                     f'<strong>{venue} {p["venue_year"]}</strong>'
                     f'<a href="../{p["permalink"]}">{esc(p["title"])}</a>'
                     f'<span class="meta">{LABELS[p["coverage"]]} · {" · ".join(p["tags"])}</span></li>')
    return ''.join(parts) + '</ul></main>'


def note_link(p):
    return (f'<a href="../../{p["permalink"]}">{esc(p["title"])}</a> '
            f'<span class="meta">{p["venue"]} {p["venue_year"]}</span>')


def guide_page(topic, guide, papers):
    out = ['<main class="wrap search info" id="content"><p><a href="../">Conference study</a></p>',
           f'<h1>{topic}</h1><h2>{esc(guide["question"])}</h2><p>{esc(guide["summary"])}</p>',
           '<p class="meta">Compare mechanisms under their reported conditions. '
           'Results from different experiments do not form a ranking.</p>']
    for c in guide["comparisons"]:
        out.append(f'<section><h2>{esc(c["focus"])}</h2><p>{esc(c["finding"])}</p><ul>')
        out.extend(f'<li>{note_link(papers[key])}</li>' for key in c["papers"])
        out.append('</ul></section>')
    out.append(f'<section><h2>What to measure</h2><p>{esc(guide["test"])}</p></section>')
    selected = sorted((p for p in papers.values() if p["tags"][0] == topic),
                      key=lambda p: (-p["venue_year"], p["venue"].casefold(), p["title"].casefold()))
    out.append(f'<section><h2>Primary reading list · {len(selected)}</h2>'
               f'<p><a href="../?topic={slug(topic)}">Browse all papers tagged {topic}</a></p>')
    for kind, label in LABELS.items():
        group = [p for p in selected if p["coverage"] == kind]
        if group:
            out.append(f'<details class="catalog"><summary>{label} · {len(group)}</summary><ol>')
            out.extend(f'<li>{note_link(p)}</li>' for p in group)
            out.append('</ol></details>')
    return ''.join(out) + '</section></main>'


def reading(p, current=None):
    kind, source = p["coverage"], p["evidence_url"]
    tags = ' · '.join(f'<a href="../{slug(t)}/">{t}</a>' for t in p["tags"])
    out = ['<main id="content" class="wrap search note"><p><a href="../">Conference study</a> · ' + tags + '</p>',
           f'<h1>{esc(p["title"])}</h1><p><a href="{esc(p["original_url"])}">{p["venue"]} {p["venue_year"]}</a>'
           f' · <a href="{esc(source)}">{esc(p["version"])}</a></p>',
           f'<p class="meta">{LABELS[kind]} · Reviewed {p["date"]} with {MODEL} · '
           f'<a href="{esc(p["source_card_url"])}">Markdown</a></p>',
           '<p class="meta">Results are reported by the authors. No independent reproduction.</p>']
    if current is not None and current[p["id"]] is not p:
        url = esc(current[p["id"]]["permalink"])
        out.append(f'<p>Archived study note · <a href="../../{url}">Read the current version</a></p>')
    if kind != "paper":
        out.append('<p><strong>Limited evidence.</strong> This note does not verify the full paper.</p>')
    for field, title in SECTIONS.items():
        body = esc(p[field])
        if field in ("mechanism", "result"):
            label, url = reference(source, kind, p["design_page" if field == "mechanism" else "result_page"])
            body += f' <a class="source" href="{esc(url)}">{label}</a>'
        out.append(f'<h2>{title}</h2><p>{body}</p>')
    return ''.join(out) + '</main>'


def render(study, document, current=None):
    if not study:
        return {}
    papers = {p["id"]: p for p in study["papers"]}
    document = partial(document, study=True, section="Conference Study")
    pages = {"study/index.html": document("Conference study", "../", overview(study), script="study.js")}
    for topic, guide in study["guides"].items():
        pages[guide["permalink"] + "index.html"] = document(
            topic, "../../", guide_page(topic, guide, papers))
    for paper in papers.values():
        pages[paper["permalink"] + "index.html"] = document(
            paper["title"], "../../", reading(paper, current))
    return pages


def search_results(study, search_fields, current=None):
    if not study:
        return ""
    papers = sorted(study["papers"], key=lambda p: (list(LABELS).index(p["coverage"]),
                                                    -p["venue_year"], p["title"].casefold()))
    visible = sum(current is None or current[p["id"]] is p for p in papers)
    rows = ['<details id="study" class="catalog"><summary>Research notes · '
            f'<span id="study-count" aria-live="polite">{visible}</span></summary>'
            '<p><a href="../study/">Compare by topic</a></p><ol>']
    for p in papers:
        terms = esc(" ".join(search_fields(p)).lower())
        archived = ' data-archived hidden' if current is not None and current[p["id"]] is not p else ''
        rows.append(f'<li data-terms="{terms}"{archived}><a href="../{p["permalink"]}">{esc(p["title"])}</a>'
                    f'<div class="meta">{p["venue"]} {p["venue_year"]} · {p["tags"][0]} · '
                    f'{LABELS[p["coverage"]]}</div></li>')
    return ''.join(rows) + '</ol></details>'
