"""Select bounded, section-linked source passages for the English technical editor."""

import re

if __package__:
    from . import reading_outline as reading
else:
    import reading_outline as reading


MAX_SECTIONS = 10
MAX_CHARS = 20_000
OVERVIEW = re.compile(r"^(?:abstract|overview|summary)\b", re.I)
BACKGROUND = re.compile(r"\b(?:background|introduction|conclusions?)\b", re.I)
MECHANISM = re.compile(r"\b(?:design|architecture|implementation|methods?|approach|mechanisms?)\b", re.I)
EXPERIMENT = re.compile(r"\b(?:setup|end[ -]to[ -]end|results?|performance|evaluation|limitations?)\b", re.I)


class _Article(reading.ArticleHTML):
    """Keep leads, figure captions and source TeX alongside the outline parser's prose."""

    def handle_starttag(self, tag, attrs):
        if self.stack and not self.stack[-1][2]:
            if tag == "br":
                self.handle_data(" ")
            elif tag == "img" or (tag == "script" and dict(attrs).get("type") == "math/tex"):
                self.handle_data(" \ufffc ")
            elif tag == "figure":
                # Keep the caption, while the base parser skips tables and graphics.
                self.stack.append((tag, *self.stack[-1][1:]))
                return
            elif tag == "math" and self.capture:
                tex = (dict(attrs).get("alttext") or "").strip()
                if 0 < len(tex) <= 320:
                    self.handle_data("×" if tex == r"\times" else "$" + tex + "$")
                    self.stack.append((tag, self.stack[-1][1], True, self.stack[-1][3]))
                    return
        super().handle_starttag(tag, attrs)
        if tag in reading.VOID:
            return
        _, area, skip, anchor = self.stack[-1]
        if area is None or skip:
            return
        if not area["sections"]:
            area["sections"].append(reading.Section("Overview", self.url, "Overview"))
        if tag == "div" and "ltx_abstract" in (dict(attrs).get("class") or "").split():
            identifier = dict(attrs).get("id") or ""
            url = self.url + "#" + identifier if reading.ANCHOR.fullmatch(identifier) else self.url
            area["sections"].append(reading.Section("Abstract", url, "Abstract"))
        if tag == "figcaption" and not self.capture:
            self.capture = (len(self.stack), tag, anchor, [])

    def handle_endtag(self, tag):
        if self.capture and self.capture[:2] == (len(self.stack), tag):
            depth, _, _, chunks = self.capture
            value = " ".join("".join(chunks).split())
            if tag.startswith("h"):
                # Unlike the short outline, include the TL;DR for the workload and baseline.
                title = re.sub(r"^\d+(?:\.\d+)*[.:]?\s+", "", value)
                if re.match(r"^tl;?dr\b", title, re.I):
                    chunks[:] = ["Summary"]
                elif reading.NONCONTENT.search(title) or re.match(r"^(?:related|prior) work\b", title, re.I):
                    chunks[:] = ["References"]
            elif value and (tag == "figcaption" or reading.MEASUREMENT.search(value)):
                # Even a short caption or bullet may carry a comparison's conditions.
                area = self.stack[depth - 1][1]
                if not area["excluded"]:
                    area["sections"][-1].paragraphs.append(value)
                self.capture = None
        super().handle_endtag(tag)


def _score(text):
    return (4 * bool(reading.MEASUREMENT.search(text)) + 3 * bool(reading.SIGNALS.search(text))
            + min(5, len(set(reading.TECHNICAL.findall(text.lower())))))


def _paragraphs(section):
    for paragraph in section.paragraphs:
        if "\ufffc" in paragraph:
            # The outline parser marks missing operands. Discard the entire
            # affected sentence instead of joining text across a missing equation.
            paragraph = " ".join(s for s in re.split(r"(?<=[.!?])\s+", paragraph) if "\ufffc" not in s)
        if paragraph:
            yield paragraph


def _fit(paragraphs, budget):
    if sum(map(len, paragraphs)) + len(paragraphs) - 1 <= budget:
        return "\n".join(paragraphs)
    paragraphs = [s for p in paragraphs for s in (re.split(r"(?<=[.!?])\s+", p) if len(p) > budget else [p])]
    chosen = []
    for i in sorted(range(len(paragraphs)), key=lambda i: _score(paragraphs[i]), reverse=True):
        if len(paragraphs[i]) <= budget:
            chosen.append(i)
            budget -= len(paragraphs[i]) + 1
    return "\n".join(paragraphs[i] for i in sorted(chosen))


def select(markup: str, url: str) -> list[dict]:
    """Return complete passages from a single article in original document order."""
    article = _Article(url.split("#", 1)[0])
    article.feed(markup)
    article.close()
    if not article.areas:
        return []
    area = max(article.areas, key=lambda a: (a["rank"], sum(len(p) for s in a["sections"] for p in s.paragraphs)))
    candidates = []
    for section in area["sections"]:
        paragraphs = list(_paragraphs(section))
        if not paragraphs:
            continue
        text = "\n".join(paragraphs)
        score = (_score(text) + min(len(text) // 350, 3)
                 + 4 * bool(EXPERIMENT.search(section.heading) or MECHANISM.search(section.family))
                 - 8 * bool(BACKGROUND.search(section.family)) + 20 * bool(OVERVIEW.match(section.heading)))
        candidates.append((score, section, paragraphs))
    ranked = sorted(range(len(candidates)), key=lambda i: candidates[i][0], reverse=True)
    chosen, seen = [], set()
    for i in ranked:
        heading = candidates[i][1].heading.casefold()
        if heading not in seen:
            seen.add(heading)
            chosen.append(i)
        if len(chosen) == MAX_SECTIONS:
            break
    # Pack shorter sections first, redistributing remaining space to long ones.
    chosen.sort(key=lambda i: sum(map(len, candidates[i][2])))
    budget = MAX_CHARS
    passages = {}
    for n, i in enumerate(chosen):
        _, section, paragraphs = candidates[i]
        overhead = len(section.heading) + len(section.url)
        text = _fit(paragraphs, budget // (len(chosen) - n) - overhead)
        if text:
            passages[i] = {"heading": section.heading, "text": text, "source_url": section.url}
            budget -= len(text) + overhead
    return [passages[i] for i in sorted(passages)]
