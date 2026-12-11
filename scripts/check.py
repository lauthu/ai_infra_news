"""Check the links and source metadata used by the news archive."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

REQUIRED = {"id", "updated", "published", "source", "url", "coverage"}
LINK = re.compile(r"\]\((<[^>]+>|[^)\s]+)\)")


def metadata(text):
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return {}
    fields = {}
    for line in lines[1:lines.index("---", 1)]:
        key, sep, value = line.partition(":")
        if sep:
            value = value.strip()
            if value.startswith('"'):
                value = json.loads(value)
            fields[key] = value
    return fields


def check(root):
    revisions = {}
    notes = [root / "README.md"]
    for folder in ("sources", "digests", "topics"):
        notes.extend(sorted((root / folder).rglob("*.md")))
    for path in notes:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(root)
        linked_sources = []
        prose = re.sub(r"^```[^\n]*\n.*?^```[^\n]*$", "", text, flags=re.M | re.S)
        prose = re.sub(r"`[^`\n]+`", "", prose)
        for link in LINK.findall(prose):
            target = urlsplit(link.strip("<>"))
            if target.scheme or target.netloc or not target.path:
                continue
            local = (path.parent / unquote(target.path)).resolve()
            if not local.is_relative_to(root) or not local.exists():
                yield f"{rel}: 链接目标不存在或超出仓库 {link}"
            elif local.is_relative_to(root / "sources") and local.suffix == ".md":
                linked_sources.append(local)
        if rel.parts[0] == "digests" and not linked_sources:
            yield f"{rel}: 日报应链接至少一篇本地来源笔记"
        if rel.parts[0] == "sources":
            try:
                fields = metadata(text)
            except ValueError as error:
                yield f"{rel}: frontmatter 无法读取 {error}"
                continue
            missing = REQUIRED - fields.keys()
            if missing:
                yield f"{rel}: 缺少 {', '.join(sorted(missing))}"
                continue
            url = urlsplit(fields["url"])
            if url.scheme not in ("https", "http") or not url.hostname:
                yield f"{rel}: 请填写原始网页地址"
            key = fields["id"], fields["updated"]
            if not key[0] or not fields["source"] or not fields["coverage"]:
                yield f"{rel}: id、source、coverage 应有值"
            if key in revisions:
                yield f"{rel}: 与 {revisions[key]} 的来源和版本相同"
            revisions[key] = rel


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors = list(check(args.root.resolve()))
    if errors:
        sys.exit("\n".join(errors))
    print("知识库链接、来源元数据和日报引用检查通过")
