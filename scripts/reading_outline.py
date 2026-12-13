"""Read distinct technical sections from the main body of a publisher's article."""

from dataclasses import dataclass, field
from html.parser import HTMLParser
import re

if __package__:
    from .public_text import plain
else:
    from public_text import plain


VOID = set("area base br col embed hr img input link meta param source track wbr".split())
SKIP = {"aside", "nav", "header", "footer", "form", "button", "script", "style", "template", "noscript",
        "table", "pre", "figure", "svg", "math"}
NONCONTENT = re.compile(r"^(?:references|bibliography|acknowledg\w*|authors?|related (?:articles|posts)|"
                        r"further reading|appendix|citation|contribut\w*|how to contribute|report(?:ing)? (?:an? )?(?:issue|bug)|"
                        r"installation|how to install|quick[ -]?start|next steps|resources|contents|table of contents|"
                        r"tl;?dr|resources|about the authors?|get(?:ting)? (?:involved|started))\b", re.I)
SIGNALS = re.compile(r"\b(?:because|instead|whereas|however|bottleneck|unlike|when|limits?|"
                     r"trade-?off|avoid\w*|replac\w*|overlap\w*|partition\w*|replicat\w*|"
                     r"redistribut\w*|interleav\w*|shard\w*|schedul\w*|fuse[ds]?|compar\w*)\b", re.I)
TECHNICAL = re.compile(r"\b(?:compute|memory|GPU|CPU|traffic|tokens?|ranks?|cache|tensors?|layers?|"
                       r"throughput|latency|parallel\w*|decode|prefill|kernel|batches|communicat\w*)\b", re.I)
ANCHOR = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}")
LINK = re.compile(r"https?://|www\.|\b[\w.-]+\.[a-z]{2,}/|@\w+|(?<!\w)#\d+", re.I)


@dataclass
class Section:
    heading: str
    url: str
    family: str
    paragraphs: list = field(default_factory=list)


class ArticleHTML(HTMLParser):
    """Prefer the central article over its listing page, navigation and related cards."""

    def __init__(self, url):
        super().__init__()
        self.url = url
        self.stack = []
        self.areas = []
        self.capture = None
        self.incomplete_heading = False

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        attrs = dict(attrs)
        if tag in {"svg", "math"} and self.capture:
            if self.capture[1].startswith("h"):
                self.incomplete_heading = True
            else:
                # Never paraphrase a calculation with its values or operands removed.
                self.capture[3].append(" \ufffc ")
        classes = set((attrs.get("class") or "").lower().split())
        area, skip, anchor = self.stack[-1][1:] if self.stack else (None, False, "")
        skip = skip or tag in SKIP or bool(classes & {"sidebar", "toc", "comments", "related-posts"})
        if tag == "section":
            anchor = attrs.get("id", "")
        rank = (3 if classes & {"markdown-body", "entry-content", "post-content", "rich_media_content"}
                else 2 if tag == "article" else 1 if tag == "main" else 0)
        if rank and not skip:
            area = {"rank": rank, "sections": [], "family": "", "excluded": False}
            self.areas.append(area)
        self.stack.append((tag, area, skip, anchor))
        if (area is not None and not skip and self.capture is None
                and tag in {"h2", "h3", "h4", "p", "li"}):
            self.incomplete_heading = False
            self.capture = (len(self.stack), tag, attrs.get("id") or anchor, [])

    def handle_data(self, text):
        if self.capture and not self.stack[-1][2]:
            self.capture[3].append(text)

    def handle_endtag(self, tag):
        for pos in range(len(self.stack) - 1, -1, -1):
            if self.stack[pos][0] != tag:
                continue
            if self.capture and self.capture[0] > pos:
                depth, kind, anchor, chunks = self.capture
                area = self.stack[depth - 1][1]
                value = " ".join("".join(chunks).split()).strip(" ¶#")
                self.capture = None
                if kind.startswith("h"):
                    if kind == "h2":
                        area["family"] = value
                    area["excluded"] = (self.incomplete_heading or not 2 <= len(value) <= 140 or bool(LINK.search(value))
                                        or bool(NONCONTENT.search(value) or NONCONTENT.search(area["family"])))
                    if not area["excluded"]:
                        url = self.url + "#" + anchor if ANCHOR.fullmatch(anchor) else self.url
                        area["sections"].append(Section(value, url, area["family"] or value))
                elif not area["excluded"] and area["sections"] and len(value) >= 45:
                    area["sections"][-1].paragraphs.append(value)
            del self.stack[pos:]
            return

    def sections(self):
        if not self.areas:
            return []
        # Related cards can contain their own article elements. Keep the strongest
        # article container and never join headings from two different works.
        area = max(self.areas, key=lambda a: (a["rank"], sum(len(p) for s in a["sections"] for p in s.paragraphs)))
        return select_sections(area["sections"])


def select_sections(sections):
    """Choose passages within sections, then spread the outline across top-level topics."""
    candidates = []
    seen = set()
    for section in sections:
        if section.heading.casefold() in seen:
            continue
        usable = [" ".join(s for s in re.split(r"(?<=[.!?])\s+", p) if "\ufffc" not in s)
                  for p in section.paragraphs if not LINK.search(p)]
        usable = [p for p in usable if len(p.split()) >= 9]
        if not usable:
            continue
        def score(p):
            return (bool(SIGNALS.search(p)), len(set(TECHNICAL.findall(p))), min(len(p.split()), 65))
        paragraphs = sorted(range(len(usable)), key=lambda i: score(usable[i]), reverse=True)[:2]
        # Preserve paragraph order and sentence boundaries wherever possible.
        selected = []
        for i in sorted(paragraphs):
            text = usable[i]
            if len(text) > 780:
                text = re.split(r"(?<=[.!?])\s+", text)[0]
            if len(text) <= 780:
                selected.append(text)
        if selected:
            seen.add(section.heading.casefold())
            candidates.append(Section(section.heading, section.url, section.family, selected))
    if len(candidates) <= 4:
        return candidates
    # Favor substantive mechanism passages over the overview when a family has both.
    ranked = sorted(range(len(candidates)),
                    key=lambda i: (not re.search(r"\b(?:introduction|background|related work|prior work)\b",
                                                  candidates[i].family, re.I),
                                   bool(SIGNALS.search(" ".join(candidates[i].paragraphs))),
                                   len(set(TECHNICAL.findall(" ".join(candidates[i].paragraphs))))), reverse=True)
    chosen, families = [], set()
    for i in ranked:
        family = candidates[i].family
        if family not in families:
            chosen.append(i)
            families.add(family)
        if len(chosen) == 4:
            break
    chosen += [i for i in ranked if i not in chosen][:4 - len(chosen)]
    # A rejected paraphrase can be replaced with a different technical section.
    backups = [i for i in ranked if i not in chosen][:4]
    return [candidates[i] for i in sorted(chosen) + backups]


def release_notes(markdown, url):
    """Project authored Markdown from the exact release API object into plain prose."""
    sections, paragraphs = [], []
    code = False
    for line in markdown.splitlines():
        line = line.strip()
        if line.startswith(("```", "~~~")):
            code = not code
            continue
        if code or not line or "<" in line and ">" in line:
            continue
        title = re.match(r"^#{1,5}\s+(.+)", line)
        if title:
            heading = title[1].strip(" #")
            sections.append(Section(heading, url, heading))
            continue
        # Remove destinations, attribution handles and PR references, retaining release changes.
        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
        line = re.sub(r"(?:\bby @\S+|https?://\S+|\(?#\d+\)?)", "", line).strip(" -*`")
        line = line.replace("`", "").strip()
        if len(line.split()) >= 5 and not line.lower().startswith(("full changelog", "contribute to", "sign in")):
            paragraphs.append(line)
            if sections:
                sections[-1].paragraphs.append(line)
    return " ".join(paragraphs)[:2200], select_sections(sections)


RATE = r"(?:req(?:uest)?s?|tokens?)(?:\s*/\s*s(?:ec(?:ond)?)?|\s+per\s+second)\b|[qt]ps\b|rps\b"
MEASUREMENT = re.compile(
    rf"[%×]|\b\d[\d.,]*\s*(?:{RATE}|x\b|ms\b|[µμ]s\b|seconds?\b|tokens?\b|(?:[kmgti]+)?b(?:/s)?\b)", re.I)
BENCHMARK_CLAIM = re.compile(
    rf"[%×]|\b\d[\d.,]*\s*(?:{RATE}|x\b|ms\b|[µμ]s\b|seconds?\b|tokens?\b|[KMG]?B/s\b)|"
    r"\b(?:raise[sd]?|increas\w*|reduc\w*|improv\w*|enhanc\w*|lower\w*|faster)\b[^.!?]{0,48}"
    r"\b(?:throughput|latency|accuracy|speed)\b", re.I)

# A short action phrase cannot faithfully convey these qualifications. Select a
# clearer source sentence instead, or keep a complete short sentence as a quote.
SENSITIVE = re.compile(
    r"\b(?:cannot|can['’]t|never|unchanged|unmodified|without|unless|not|neither|nor|only (?:if|when)|"
    r"would|could|might|may|for (?:example|instance)|counterexample|suppose|if|"
    r"fails?|failed|mistakenly|incorrectly|erroneously|violat\w*|ineligible)\b", re.I)
PROCEDURE = re.compile(r"^(?:run|execute|download|install|save|open|click|type|paste|invoke|enter|launch)\b", re.I)


def mechanism_context(section):
    # One identifiable operation per draft prevents the editor from combining the
    # result of one kernel with the mechanism or hardware of a neighboring kernel.
    candidates = [s.strip() for p in section.paragraphs for s in re.split(r"(?<=[.!?])\s+", p)
                  if 8 <= len(s.split()) <= 72 and not MEASUREMENT.search(s)
                  and not s.rstrip().endswith(":") and not SENSITIVE.search(s) and not PROCEDURE.search(s)
                  and not re.match(r"(?:Table|Figure|Fig\.|This post|Read more|We show)\b", s, re.I)
                  and not re.search(r"(?:following|below|example) (?:code|command|snippet)|(?:run|execute) the following|"
                                    r"open (?:an? )?(?:bug|issue)|file (?:an? )?(?:bug|issue)|bug report|provide feedback", s, re.I)]
    heading_terms = set(re.findall(r"[a-z][a-z0-9-]+", section.heading.lower())) - {"for", "the", "and", "with", "as", "from", "to"}
    def priority(s):
        operation = re.search(r"\b(?:fetch|keep|split|run|dispatch|reus|schedul|replac|load|"
                              r"partition|replicat|overlap|place|write|assign|estim|share|fuse|select|"
                              r"transfer|route|map|compress|remov|copy|giv)\w*\b", s, re.I)
        return (bool(operation or re.search(r"\bcap(?:ped|s)?\b", s, re.I)),
                bool(SIGNALS.search(s)), len(set(TECHNICAL.findall(s))), -abs(len(s.split()) - 25),
                len(heading_terms.intersection(re.findall(r"[a-z][a-z0-9-]+", s.lower()))))
    return max(candidates, key=priority) if candidates else ""


FUNCTION_WORDS = set("""a an the that this these those it its they them their there here to of from in on at
    for into by with as than and or is are was were be been being do does has have had s the authors describe
    using uses use used via using through which who how where then each all both also based""".split())

# Only small, interchangeable vocabulary groups. Technical names, objective functions,
# evidence types and axes of comparison must come from the individual source sentence.
EQUIVALENTS = (("extra", "additional", "surplus", "spare"), ("fetch", "read"), ("split", "partition", "shard"),
               ("store", "keep", "retain", "hold"), ("group", "batch"), ("give", "provide"),
               ("idle", "inactive"), ("size", "sized"), ("peer", "neighbor"), ("employ", "use"),
               ("whole", "entire"), ("determine", "decide"), ("cap", "limit"), ("shard", "portion"),
               ("increase", "ascend"), ("decrease", "descend"), ("while", "and"),
               ("match", "align", "coincide"), ("establish", "prove"), ("over", "via", "through"),
               ("across", "among"), ("preparation", "prepare"))


def forms(word):
    variants = {word}
    for suffix in ("ies", "es", "s", "ing", "ed"):
        if len(word) >= len(suffix) + 3 and word.endswith(suffix):
            root = word[:-len(suffix)]
            if suffix == "ies":
                variants.add(root + "y")
            else:
                variants.update([root, root + "e"])
                if len(root) > 2 and root[-1] == root[-2]:
                    variants.add(root[:-1])
    return variants


def supported_terms(value, source):
    def tokens(text):
        return re.findall(r"[a-z0-9]+", text.casefold())
    known = set().union(*(forms(w) for w in tokens(source)))
    for group in EQUIVALENTS:
        if known.intersection(group):
            known.update(group)
    return all(word in FUNCTION_WORDS or known.intersection(forms(word)) for word in tokens(value))


def grounded(value, source):
    if not isinstance(value, str):
        raise ValueError("Expected an English note")
    value = re.sub(r"^We ", "The authors ", " ".join(value.split()))
    if value[:1].islower() and not any(ch.isupper() for ch in value.split()[0]):
        value = value[:1].upper() + value[1:]
    if (not plain(value) or not 7 <= len(value.split()) <= 60 or not value.endswith((".", "!", "?")) or
            re.search(r"[\x00-\x1f<>\x7f\[\]`\\@\u3400-\u9fff]|\b(?:we|our)\b", value, re.I) or LINK.search(value)):
        raise ValueError("Expected bounded English prose")
    # A bare performance figure cannot represent its baseline and workload here. Structured
    # measurements have separate fields. Product/configuration names such as FP8 remain usable.
    if BENCHMARK_CLAIM.search(value):
        raise ValueError("Benchmark statements require scoped evidence")
    for change in (r"\b(?:reduc|decreas|lower|eliminat|avoid)\w*", r"\b(?:improv|enhanc|increas|rais|boost)\w*"):
        if re.search(change, value, re.I) and not re.search(change, source, re.I):
            raise ValueError("The paraphrase introduces a directional claim")
    source_tokens = re.findall(r"[\w-]+", source.casefold())
    words = re.findall(r"[\w-]+", value.casefold())
    if any(w not in source_tokens for w in words if any(c.isdigit() for c in w)):
        raise ValueError("The note introduced a number")
    shared = {w for w in words if len(w) >= 4 and w in source_tokens}
    if len(shared - {"with", "which", "that", "from", "this", "these", "into", "they", "their", "each"}) < 2:
        raise ValueError("The note lacks identifying source terms")
    if SENSITIVE.search(source) or SENSITIVE.search(value) or PROCEDURE.search(source) or not supported_terms(value, source):
        raise ValueError("The paraphrase changes source terminology or requires a qualified reading")
    for constraint in (r"\bcan\b", r"\bwhen\b", r"\bbefore\b", r"\bafter\b",
                       r"\binstead\b", r"\bsame\b", r"\blow\b"):
        if bool(re.search(constraint, source, re.I)) != bool(re.search(constraint, value, re.I)):
            raise ValueError("The paraphrase changes an explicit qualifier")
    phrases = {tuple(source_tokens[i:i+10]) for i in range(len(source_tokens) - 9)}
    if words == source_tokens or any(tuple(words[i:i+10]) in phrases for i in range(len(words) - 9)):
        raise ValueError("The note quotes too much")
    return value


def excerpts(sections):
    """A bounded quotation fallback with at most 24 quoted body words across the entry."""
    notes, remaining = [], 24
    for section in sections:
        sentences = [s for p in section.paragraphs for s in re.split(r"(?<=[.!?])\s+", p)
                     if 5 <= len(s.split()) <= min(12, remaining) and s.endswith(".")
                     and plain(s) and plain(section.heading) and TECHNICAL.search(s) and not MEASUREMENT.search(s)
                     and not re.match(r"(?:Past that|At that|This|They|It|These|Those|We|Fig(?:ure)?)\b", s, re.I)]
        if sentences:
            choice = max(sentences, key=lambda s: (bool(SIGNALS.search(s)), len(s.split())))
            notes.append({"heading": section.heading, "body": f'The publisher writes, “{choice}”',
                          "source_url": section.url})
            remaining -= len(choice.split())
    return notes


def commit_notes(comparison, repo):
    """Use commits only for an exact, forward tag comparison in the configured repository."""
    base = comparison.get("base_commit", {}).get("sha")
    if (comparison.get("status") != "ahead" or not isinstance(base, str) or not re.fullmatch(r"[a-f0-9]{40}", base)
            or comparison.get("merge_base_commit", {}).get("sha") != base):
        return "", []
    selected = []
    for commit in comparison.get("commits", []):
        sha = commit.get("sha", "")
        url = f"https://github.com/{repo}/commit/{sha}"
        if not re.fullmatch(r"[a-f0-9]{40}", sha) or commit.get("html_url") != url:
            continue
        lines = commit.get("commit", {}).get("message", "").strip().splitlines()
        if not lines or re.match(r"(?:Merge\b|bump\b|release\b|chore(?:\(|:))", lines[0], re.I):
            continue
        subject = re.sub(r"\s*\(#\d+\)$", "", lines[0])
        label = re.match(r"([\w-]+)(?:\(([\w.-]+)\))?:\s*(.+)", subject)
        if label:
            subject = label[3]
        # Commit messages can contain contributor metadata, code and follow-up cherry-pick trailers.
        detail = next((p for p in "\n".join(lines[1:]).strip().split("\n\n")
                       if 25 <= len(p) <= 1000 and not LINK.search(p) and not re.search(
                           r"Signed-off-by|Co-authored-by|cherry.picked|\x60|^[-*]|https?://", p, re.I)), "")
        subject = " ".join(subject.split())
        if len(subject.split()) < 4 or LINK.search(subject):
            continue
        area = label[2] if label and label[2] else ""
        heading = f"{area} change" if area else subject[:120]
        priority = int(bool(label and label[1].lower() in {"perf", "feat", "fix"}))
        selected.append((priority, Section(heading, url, sha, [subject + ".", " ".join(detail.split())] if detail
                                           else [subject + "."])))
    selected.sort(key=lambda row: -row[0])
    sections = [s for _, s in selected[:4]]
    text = " ".join(s.paragraphs[0] for s in sections)
    return text, sections


def covers_multiple(lead, notes):
    """Require concepts identifying two distinct sections and reject a newly named system."""
    source = " ".join(p["heading"] + " " + p["body"] for p in notes)
    labels = re.findall(r"\b[A-Za-z][A-Za-z0-9_-]*", lead)
    if any(not re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", source, re.I)
           for word in labels[1:] if any(c.isupper() or c.isdigit() for c in word)):
        return False
    def terms(text):
        return set(re.findall(r"\b[a-z][a-z0-9-]{3,}\b", text.casefold())) - {
            "each", "uses", "from", "this", "with", "while", "that", "their", "have", "implementation", "change"}
    vocab = [terms(p["heading"] + " " + p["body"]) for p in notes]
    actual = terms(lead)
    return sum(bool(actual & (v - set().union(*(others for j, others in enumerate(vocab) if j != i))))
               for i, v in enumerate(vocab)) >= 2
