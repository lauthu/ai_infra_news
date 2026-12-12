"""Check the links and source metadata used by the news archive."""
import argparse
from datetime import date
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

if __package__:
    from . import technical_evidence
else:
    import technical_evidence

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
    for path in sorted((root / "evidence").glob("*.json")):
        try:
            technical_evidence.read_file(root, path)
        except (ValueError, OSError) as error:
            yield f"{path.relative_to(root)}: {error}"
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
                yield f"{rel}: Missing or out-of-repository link {link}"
            elif local.is_relative_to(root / "sources") and local.suffix == ".md":
                linked_sources.append(local)
        if rel.parts[0] == "digests" and not linked_sources:
            yield f"{rel}: Digest must link to at least one archived source"
        if rel.parts[0] == "sources":
            try:
                fields = metadata(text)
            except ValueError as error:
                yield f"{rel}: Invalid frontmatter {error}"
                continue
            missing = REQUIRED - fields.keys()
            if missing:
                yield f"{rel}: Missing {', '.join(sorted(missing))}"
                continue
            url = urlsplit(fields["url"])
            if url.scheme not in ("https", "http") or not url.hostname:
                yield f"{rel}: Expected a source URL"
            key = fields["id"], fields["updated"]
            if not key[0] or not fields["source"] or not fields["coverage"]:
                yield f"{rel}: Expected nonempty id, source and coverage"
            if key in revisions:
                yield f"{rel}: Duplicate source revision also present in {revisions[key]}"
            revisions[key] = rel


def public_edition_errors(root, day):
    """Verify that every generated article reaches the reading page and agent index."""
    if __package__:
        from . import build_pages
    else:
        import build_pages

    digest = root / "digests" / f"{day}.md"
    try:
        warnings = []
        result = build_pages.parse_edition(digest.read_text(encoding="utf-8"), day, report=warnings.append)
        if result is None or warnings:
            return warnings or [f"{day}: no readable edition"]
        records = build_pages.make_records(root, [result])
        return [f"{day}: missing digest outline for {record['id']}"
                for item, record in zip(result.items, records) if record["outline"] and not item.outline_block]
    except (OSError, ValueError) as exc:
        return [f"{day}: {exc}"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--public-edition", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="Verify the projection of one generated daily digest before publishing.")
    args = parser.parse_args()
    errors = list(check(args.root.resolve()))
    if args.public_edition:
        errors.extend(public_edition_errors(args.root.resolve(), args.public_edition))
    if errors:
        sys.exit("\n".join(errors))
    print("Archive links, source metadata and digest references passed")
