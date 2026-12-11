"""Render the public, English reading brief from the archive’s English digest Markdown."""

import argparse
from dataclasses import dataclass
from datetime import date
import html
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import unicodedata
from urllib.parse import unquote, urlsplit


DAY_FILE = re.compile(r"(\d{4}-\d{2}-\d{2})\.md")
FIRST_FILE = "2026-12-11.first.md"
CARD = r"\[Source note\]\(\.\./sources/\d{4}-\d{2}/[A-Za-z0-9_-]+\.md\)"
META = (r"\*(?:arXiv|vLLM Blog|NVIDIA Developer Blog|Meituan Tech|SGLang releases|vLLM releases|"
        r"FlashInfer releases|Reading inbox); (?:publisher abstract|selected paragraphs from the original|"
        r"publisher page description|feed excerpt|title and link only); (?:local model|source excerpt|metadata)\.\*")
TRAILER = re.compile(r"(.+?) " + META + r" " + CARD + r" · \[Original source\]\((https://[^\s()<>]+)\)")
FIRST_TRAILER = re.compile(r"(.+?) " + CARD + r" · \[(?:Paper, section \d+(?:\.\d+)*|Figure \d+)\]\((https://[^\s()<>]+)\)")
END = {"related reading", "further reading", "coverage", "collection coverage", "reader notes",
       "personal notes", "my notes", "private notes", "internal notes", "notes", "comments", "annotations"}
RELEASES = {"sgl-project/sglang": "SGLang", "vllm-project/vllm": "vLLM", "flashinfer-ai/flashinfer": "FlashInfer"}
UNSAFE = re.compile(
    r"[<>\[\]`@＠\\]|(?:[a-z][a-z\d+.\-]*:(?://|/)|\b(?:mailto|javascript|data|file):)|"
    r"(?:^|[\s(])(?:~?/[^\s]|\.\.?/)|\b(?:localhost|www\.)|\b(?:\d{1,3}\.){3}\d{1,3}\b|"
    r"\b[\w-]+\.[a-z]{2,}(?:[/?#:]|\b)|\b(?:digests|sources|topics|inbox)/|"
    r"\b[A-Z]:[\\/]|(?<!\w)#\d+|(?:\*\*|__|<!--|-->)", re.I)
LANGUAGE = re.compile(r"[\u3400-\u9fff\u3040-\u30ff]")
CODE_NAMES = re.compile(r"(?<![\w./:@-])(?:llama\.cpp|torch\.(?:compile|export|cuda\.graph|distributed))"
                        r"(?=$|[\s,;)]|\.(?=\s|$))")


@dataclass(frozen=True)
class Item:
    title: str
    paragraphs: tuple
    publisher: str
    url: str


@dataclass(frozen=True)
class Edition:
    day: date
    first: bool
    items: tuple

    @property
    def slug(self):
        return self.day.isoformat() + ("-first" if self.first else "")

    @property
    def label(self):
        return f"{self.day:%B} {self.day.day}, {self.day.year}" + (" · First edition" if self.first else "")


def plain(raw):
    # Only unescape the literal punctuation that our editorial writer emits.
    value = re.sub(r"\\([*_!|~#])", r"\1", html.unescape(raw)).strip()
    if (not value or len(value) > 2400 or LANGUAGE.search(value) or not re.search("[A-Za-z]", value)
            or any(unicodedata.category(c).startswith("C") for c in value)):
        return None
    # Inspect decoded forms too, without putting those forms back into the published text.
    inspect = unicodedata.normalize("NFKC", value)
    for _ in range(3):
        if UNSAFE.search(CODE_NAMES.sub("codeSymbol", inspect)):
            return None
        decoded = html.unescape(unquote(inspect))
        if decoded == inspect:
            return value
        inspect = decoded
    return None


def original(raw):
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
    if host == "tech.meituan.com" and re.fullmatch(r"/\d{4}/\d{2}/\d{2}/[A-Za-z0-9_-]+\.html", path):
        return "Meituan Tech", raw
    if host == "github.com":
        for repo, name in RELEASES.items():
            if re.fullmatch("/" + re.escape(repo) + r"/releases/tag/[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", path):
                return name + " releases", raw
    if host == "mp.weixin.qq.com" and re.fullmatch(r"/s/[A-Za-z0-9_-]{16,64}", path):
        return "WeChat", raw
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
        if len(body) != (1 if first else 2) or any("\n" in block for block in body):
            continue
        match = (FIRST_TRAILER if first else TRAILER).fullmatch(body[-1])
        if not match:
            continue
        source = original(match[2])
        body = body[:-1] + [match[1]]
        content = [plain(field) for field in [title] + body]
        if source and all(content):
            items.append(Item(content[0], tuple(content[1:]), *source))
    omitted = len(sections) - len(items)
    if omitted and report:
        report(f"{day}: omitted {omitted} unrecognized or unsafe item section(s)")
    return Edition(day, first, tuple(items)) if items else None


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
            if not matched and not first:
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
                result = parse_edition(data.decode("utf-8"), day, first, report)
            except (UnicodeError, ValueError):
                if report:
                    report(f"{name[:10]}: skipped invalid date or encoding")
                continue
            if result:
                editions.append(result)
    finally:
        os.close(directory)
    if not editions:
        raise ValueError("No eligible English digest items to publish")
    return sorted(editions, key=lambda e: (e.day, not e.first), reverse=True)


CSS = """*{box-sizing:border-box}
:root{color-scheme:light;--paper:#fbfaf6;--ink:#192c29;--muted:#4d645d;--rule:#cbd5cb;--accent:#165b49}
body{margin:0;color:var(--ink);background:var(--paper);font:1rem/1.65 Inter,system-ui,-apple-system,sans-serif}
a{color:var(--accent);text-decoration-thickness:.08em;text-underline-offset:.2em}
a:hover{text-decoration-thickness:.15em}a:focus-visible{outline:3px solid #b26227;outline-offset:4px}
.skip{position:absolute;left:1rem;top:-5rem;background:#fff;padding:.5rem}.skip:focus{top:.5rem}
header{border-top:5px solid var(--accent);border-bottom:1px solid var(--rule)}
.wrap{width:min(70rem,100% - 3rem);margin-inline:auto}.mast{display:flex;align-items:center;justify-content:space-between;gap:1rem;min-height:5.25rem}
.brand{color:var(--ink);font:700 clamp(1.35rem,3vw,2rem)/1.15 Baskervville,Georgia,serif;text-decoration:none}
.layout{display:grid;grid-template-columns:minmax(0,44rem) minmax(12rem,1fr);gap:clamp(3rem,8vw,8rem);padding-block:clamp(2rem,5vw,4.5rem)}
h1,h2{font-family:Baskervville,Georgia,serif;letter-spacing:-.025em;text-wrap:balance}h1{font-size:clamp(2.35rem,5.4vw,4.35rem);line-height:1.06;margin:0 0 1.65rem}
article{border-top:1px solid var(--rule);padding-block:1.6rem}article h2{font-size:clamp(1.5rem,3vw,2.05rem);line-height:1.18;margin:0 0 1rem}
p{margin:.7rem 0}.source{display:inline-block;font-size:.9rem;font-weight:650;margin-top:.4rem}
nav{border-left:1px solid var(--rule);padding-left:1.4rem}nav h2{font-family:inherit;letter-spacing:0;font-size:1rem;margin:.2rem 0 1rem}
nav ul{padding:0;list-style:none}nav li{margin:0 0 .7rem}nav a[aria-current=page]{font-weight:700}
@media(max-width:48rem){.layout{display:block}.wrap{width:calc(100% - 2rem)}nav{padding:1.5rem 0 0;border-left:0;border-top:1px solid var(--rule)}.mast{min-height:4.5rem}}
@media print{body{background:white;color:black}.layout{display:block}nav,.skip,.archive-link{display:none}a{color:inherit}}"""


def page(edition, editions, home):
    prefix = "" if home else "../"
    esc = html.escape
    archive = []
    for e in editions:
        current = ' aria-current="page"' if e.slug == edition.slug else ""
        archive.append(f'<li><a{current} href="{prefix}{e.slug}/">{esc(e.label)}</a></li>')
    articles = []
    for item in edition.items:
        paragraphs = "".join(f"<p>{esc(p)}</p>" for p in item.paragraphs)
        articles.append(f'<article><h2>{esc(item.title)}</h2>{paragraphs}<a class="source" '
                        f'href="{esc(item.url, quote=True)}" rel="external noreferrer">Read on {esc(item.publisher)}</a></article>')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; base-uri 'none'; form-action 'none'">
<title>{esc(edition.label)} · AI Infrastructure Brief</title><link rel="stylesheet" href="{prefix}styles.css"></head>
<body><a class="skip" href="#brief">Skip to digest</a><header><div class="wrap mast">
<a class="brand" href="{prefix}./">AI Infrastructure Brief</a><a class="archive-link" href="#archive">Editions</a></div></header>
<div class="wrap layout"><main id="brief"><h1><time datetime="{edition.day}">{esc(edition.label)}</time></h1>
{''.join(articles)}</main><nav id="archive" aria-label="Edition archive"><h2>Edition archive</h2><ul>{''.join(archive)}</ul></nav></div></body></html>
'''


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
    files = {"index.html": page(editions[0], editions, True), "styles.css": CSS + "\n"}
    files.update({f"{e.slug}/index.html": page(e, editions, False) for e in editions})
    output.mkdir(parents=True, exist_ok=True)
    for name, contents in files.items():
        path = output / name
        if "/" in name:
            path.parent.mkdir(exist_ok=False)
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
