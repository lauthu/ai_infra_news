"""Project a small numeric table excerpt from a primary arXiv HTML paper."""

from html.parser import HTMLParser
import re


# A table with grouped headers, merged cells or nested tables needs editorial interpretation.
ANCHOR = re.compile(r"[A-Za-z0-9_.-]{1,100}")
MEASURE = re.compile(r"throughput|latency|speedup|time.to.first|TTFT|TPOT|TBT|tokens/s|"
                     r"memory|runtime|accuracy|bandwidth|utilization|performance", re.I)
NUMBER = re.compile(r"[≈<>≤≥~+−-]?\s*\d[\d,]*(?:\.\d+)?"
                    r"(?:\s*(?:±|–|-)\s*\d+(?:\.\d+)?)?"
                    r"(?:\s*(?:%|[×x]|[µμnm]?s|sec|[KMGT]i?B(?:/s)?|tok(?:ens)?/s))?", re.I)
SAFE_TEXT = re.compile(r"[^\x00-\x1f\x7f]{1,120}\Z")


def validate(tables):
    if not isinstance(tables, list) or len(tables) > 1:
        raise ValueError("Expected at most one table excerpt per paper")
    for table in tables:
        if not isinstance(table, dict) or set(table) != {"label", "columns", "rows", "source_url"}:
            raise ValueError("Invalid table excerpt fields")
        url = table["source_url"]
        if not isinstance(url, str) or not re.fullmatch(
                r"https://arxiv\.org/html/[\w./-]+#[\w.-]{1,100}", url):
            raise ValueError("Expected an anchored arXiv table URL")
        cols, rows = table["columns"], table["rows"]
        if (not isinstance(cols, list) or not 2 <= len(cols) <= 6 or not isinstance(rows, list)
                or not 2 <= len(rows) <= 4):
            raise ValueError("Invalid table excerpt dimensions")
        if any(not isinstance(row, list) or len(row) != len(cols) for row in rows):
            raise ValueError("Inconsistent table excerpt width")
        values = [table["label"], *cols, *(cell for row in rows for cell in row)]
        if any(not isinstance(cell, str) or not SAFE_TEXT.fullmatch(cell) or not cell.strip()
               for cell in values):
            raise ValueError("Table excerpts require short plain-text cells")


class TableReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.figure_depth = 0
        self.table_depth = 0
        self.anchor = ""
        self.results = []
        self.rows = []
        self.row = None
        self.cell = None
        self.caption = None
        self.caption_text = ""
        self.math = False
        self.tables_seen = 0
        self.unsupported = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "figure" and not self.figure_depth:
            if "ltx_table" in (a.get("class") or "").split() and ANCHOR.fullmatch(a.get("id") or ""):
                self.start_figure(a["id"])
            return
        if not self.figure_depth:
            return
        if tag == "figure":
            self.figure_depth += 1
            self.unsupported = True
        elif tag == "figcaption":
            self.caption = []
        elif tag == "table":
            self.tables_seen += 1
            self.table_depth += 1
            self.unsupported |= self.tables_seen > 1
        elif tag == "tr" and self.table_depth:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
            self.unsupported |= any(a.get(attr, "1") != "1" for attr in ("rowspan", "colspan"))
        elif tag == "math":
            # MathML often repeats visually rendered content in a separate annotation.
            # Only keep simple numeric math where its plain-text representation is unambiguous.
            self.math = True
            if self.cell is not None:
                value = (a.get("alttext") or "").replace(r"\%", "%").replace(r"\times", "×")
                if not NUMBER.fullmatch(value):
                    self.unsupported = True
                self.cell.append(value)
        elif self.cell is not None and tag in ("script", "style", "br", "sup", "sub", "img", "svg"):
            # Flattening 10<sup>3</sup> as 103 or joining two lines changes the measurement.
            self.unsupported = True

    def start_figure(self, anchor):
        self.anchor = anchor
        self.figure_depth = 1
        self.rows = []
        self.caption = self.cell = self.row = None
        self.caption_text = ""
        self.unsupported = self.math = False
        self.table_depth = self.tables_seen = 0

    def handle_data(self, data):
        if self.math:
            return
        if self.caption is not None:
            self.caption.append(data)
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if not self.figure_depth:
            return
        if tag == "math":
            self.math = False
        elif tag == "figcaption" and self.caption is not None:
            self.caption_text = " ".join("".join(self.caption).split())
            self.caption = None
        elif tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        elif tag == "table" and self.table_depth:
            self.table_depth -= 1
        elif tag == "figure":
            self.figure_depth -= 1
            if not self.figure_depth and not self.unsupported and self.tables_seen == 1:
                self.results.append((self.anchor, self.caption_text, self.rows))


def extract(html, source_url):
    """Keep the first rows of a single labeled table in the authors' original order."""
    reader = TableReader()
    reader.feed(html)
    candidates = []
    for anchor, caption, all_rows in reader.results:
        if len(all_rows) < 3 or not re.match(r"Table\s+[A-Za-z]?\d+", caption, re.I):
            continue
        columns, rows = all_rows[0], all_rows[1:]
        if not 2 <= len(columns) <= 6 or any(len(row) != len(columns) for row in rows):
            continue
        # Keep an empty corner heading readable. Every measurement column needs its own label.
        columns = [columns[0] or "Row", *columns[1:]]
        if not all(columns) or len(set(columns)) != len(columns):
            continue
        if not all(any(NUMBER.fullmatch(c) for c in row[1:]) for row in rows):
            continue
        score = len(MEASURE.findall(" ".join([caption, *columns])))
        if not score:
            continue
        first_sentence = re.split(r"(?<=[.!?])\s+", caption, maxsplit=1)[0]
        words = first_sentence.split()
        label = " ".join(words[:13])
        if len(words) > 13:
            label += "…"
        table = {"label": label, "columns": columns, "rows": rows[:4],
                 "source_url": source_url + "#" + anchor}
        try:
            validate([table])
        except ValueError:
            continue
        candidates.append((score, table))
    return [max(candidates, key=lambda pair: pair[0])[1]] if candidates else []
