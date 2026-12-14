"""Plain text accepted by the public English archive."""

import html
import re
import unicodedata
from urllib.parse import unquote


UNSAFE = re.compile(
    r"[<>\[\]`@＠\\]|(?:[a-z][a-z\d+.\-]*:(?://|/)|\b(?:mailto|javascript|data|file):)|"
    r"(?:^|[\s(])(?:~?/[^\s]|\.\.?/)|\b(?:localhost|www\.)|\b(?:\d{1,3}\.){3}\d{1,3}\b|"
    r"\b[\w-]+\.[a-z]{2,}(?:[/?#:]|\b)|\b(?:digests|sources|topics|inbox)/|"
    r"\b[A-Z]:[\\/]|(?<!\w)#\d+|(?:\*\*|__|<!--|-->)", re.I)
LANGUAGE = re.compile(r"[\u3400-\u9fff\u3040-\u30ff]")
CODE_NAMES = re.compile(r"(?<![\w./:@-])(?:llama\.cpp|Node\.js|torch\.(?:compile|export|cuda\.graph|distributed))"
                        r"(?=$|[\s,;)]|\.(?=\s|$))")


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


def search_fields(item, *, history=False):
    """Keep superseded claims and change logs out of default Pages and FTS matches."""
    if item.get("source_type") == "study":
        prose = " ".join((item["id"], item["venue"], str(item["venue_year"]), item["version"],
                          item["coverage"], item["problem"], item["mechanism"], item["limits"], item["check"]))
        return item["title"], " ".join(item["tags"]), prose, item["result"], ""
    prose = [item.get(k) or "" for k in (
        "id", "publisher", "account_name", "source_id", "source_type",
        "published_date", "date", "edition", "original_url",
    )]
    # FTS treats the revision suffix as part of the paper number. Keep its bare ID
    # searchable without indexing other editions' URLs from the appearances list.
    paper = re.match(r"https://arxiv\.org/(?:html|abs)/(\d{4}\.\d{4,5})v\d+\b", item.get("original_url", ""))
    if paper:
        prose.append(paper[1])
    current = item.get("review", item)
    archive = ""
    if history and "review" in item:
        archive = " ".join([*item["tags"], reading_text(item), evidence_text(item), current.get("changes", "")])
    prose.append(reading_text(current))
    tags = " ".join(current.get("tags", item["tags"]))
    return item["title"], tags, " ".join(prose), evidence_text(current), archive


def reading_text(item):
    return " ".join(item.get(k) or "" for k in (
        "summary", "analysis", "editorial_context", "metric_provenance", "reviewed_on",
    ))


def evidence_text(item):
    evidence = []
    for name in ("outline", "formulas", "metrics", "figures"):
        for entry in item.get(name, []):
            evidence.extend(str(v) for k, v in entry.items() if k != "source_url")
    for table in item.get("result_tables", []):
        evidence.extend([table["label"], *table["columns"]])
        for row in table["rows"]:
            evidence.extend(row)
    return " ".join(evidence)
