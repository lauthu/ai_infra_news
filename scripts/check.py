"""Check the links and source metadata used by the news archive."""
import argparse
from datetime import date
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

if __package__:
    from . import build_pages, collect, technical_evidence
    from .source_card import metadata, source_path
else:
    import build_pages
    import collect
    import technical_evidence
    from source_card import metadata, source_path

REQUIRED = {"id", "updated", "published", "source", "url", "coverage"}
LINK = re.compile(r"\]\((<[^>]+>|[^)\s]+)\)")


def check(root):
    root = root.resolve()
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
            try:
                _, _, version = collect.urls(fields["url"])
                if fields["id"] != technical_evidence.evidence_id(fields["url"]):
                    yield f"{rel}: Source ID does not match the original URL"
            except ValueError as error:
                yield f"{rel}: Invalid source URL: {error}"
                continue
            # Different arXiv revisions can share an announcement timestamp. The
            # same revision can also reach us via RSS and a backfill on different days.
            key = fields["id"], version or fields["updated"]
            if not key[0] or not fields["source"] or not fields["coverage"]:
                yield f"{rel}: Expected nonempty id, source and coverage"
            if key in revisions:
                yield f"{rel}: Duplicate source revision also present in {revisions[key]}"
            revisions[key] = rel


def projection_errors(root, edition, text):
    """Check the links and revisions independently of the public parser's section boundaries."""
    root = root.resolve()
    links = re.findall(build_pages.CARD, text)
    if links != [item.card for item in edition.items]:
        yield f"{edition.slug}: source cards differ between Markdown and the reading page"
    records = build_pages.make_records(root, [edition])
    for item, record in zip(edition.items, records):
        if record["outline"] and not item.outline_block:
            yield f"{edition.slug}: missing digest outline for {record['id']}"
        card = root / item.card
        if not card.resolve().is_relative_to(root / "sources") or not card.is_file():
            yield f"{edition.slug}: missing source card {item.card}"
            continue
        body = card.read_text(encoding="utf-8")
        fields = metadata(body)
        if fields.get("id") != record["id"] or collect.urls(fields.get("url", "")) != collect.urls(item.url):
            yield f"{edition.slug}: {item.card} does not match the cited source and revision"
        elif (not edition.first and not edition.window_start and build_pages.CARD_NAME.fullmatch(item.card)
              and ("updated" not in fields or source_path(edition.day, fields) != item.card)):
            yield f"{edition.slug}: wrong edition or update timestamp for {item.card}"
        if item.venue and (fields.get("source") != "proceedings" or fields.get("venue") != item.venue
                           or fields.get("venue_year") != str(item.venue_year)):
            yield f"{edition.slug}: conference metadata differs from {item.card}"
        if item.outline_block and item.outline_block.split("\n\n", 1)[1] not in body:
            yield f"{edition.slug}: {item.card} differs from the published outline"


def public_edition_errors(root, day):
    """Verify that every generated article reaches the reading page and agent index."""
    digest = root / "digests" / f"{day}.md"
    try:
        warnings = []
        text = digest.read_text(encoding="utf-8")
        result = build_pages.parse_edition(text, day, report=warnings.append)
        if result is None or warnings:
            return warnings or [f"{day}: no readable edition"]
        return list(projection_errors(root, result, text))
    except (OSError, ValueError) as exc:
        return [f"{day}: {exc}"]


def public_archive_errors(root):
    errors = []
    eligible = set()
    try:
        build_pages.conference_study.load(root)
        for edition in build_pages.read_editions(root, report=errors.append):
            name = edition.slug.replace("-retrospective", ".retrospective").replace("-first", ".first")
            text = (root / "digests" / f"{name}.md").read_text(encoding="utf-8")
            errors.extend(projection_errors(root, edition, text))
            if edition.slug == edition.day.isoformat():
                for item in edition.items:
                    eligible.add(root / "reviews" / edition.slug / f"{technical_evidence.evidence_id(item.url)}.json")
        for path in sorted((root / "reviews").rglob("*.json")):
            if path not in eligible:
                errors.append(f"{path.relative_to(root)}: no matching daily edition and source")
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--public-edition", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="Verify the projection of one generated daily digest before publishing.")
    parser.add_argument("--public-archive", action="store_true",
                        help="Check all English editions and their source cards before deploying Pages.")
    args = parser.parse_args()
    errors = list(check(args.root.resolve()))
    if args.public_edition:
        errors.extend(public_edition_errors(args.root.resolve(), args.public_edition))
    if args.public_archive:
        errors.extend(public_archive_errors(args.root.resolve()))
    if errors:
        sys.exit("\n".join(errors))
    print("Archive links, source metadata and digest references passed")
