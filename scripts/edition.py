"""Create a source-grounded English AI infrastructure edition from collected feed items."""

import argparse
from collections import Counter
from contextlib import ExitStack
from datetime import date, datetime
import fcntl
import json
import os
from pathlib import Path
import posixpath
import re
import sqlite3
import sys
import tempfile
from urllib.parse import quote

if __package__:
    from . import brief, build_pages, check, editorial, technical_evidence
    from .source_card import metadata, source_path
else:
    import brief
    import build_pages
    import check
    import editorial
    import technical_evidence
    from source_card import metadata, source_path


TOPICS = {
    "Inference serving and scheduling": ("serving-scheduling", "How does scheduling affect inference latency and throughput?"),
    "KV cache and decoding": ("kv-cache-decoding", "Which KV-cache and decoding choices matter for the workload?"),
    "GPU kernels": ("gpu-kernels", "When does a kernel improvement reach the application?"),
    "Generative recommendation": ("generative-recommendation", "How do retrieval and decoding affect recommendation serving?"),
    "Distributed training and communication": ("distributed-training", "Where does communication limit parallel workloads?"),
    "Clusters and storage": ("clusters-storage", "Which system resource limits the workload at cluster scale?"),
}
SOURCES = {"arxiv": "arXiv", "nvidia-blog": "NVIDIA Developer Blog", "vllm-blog": "vLLM Blog",
           "meituan": "Meituan Tech", "sglang-releases": "SGLang releases",
           "vllm-releases": "vLLM releases", "flashinfer-releases": "FlashInfer releases",
           "inbox": "Reading inbox"}
MARK = "<!-- end of generated evidence -->"


def atomic_write(path, text):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as tmp:
        temp_path = Path(tmp.name)
        try:
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        except BaseException:
            temp_path.unlink(missing_ok=True)
            raise
    try:
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


def destination(root, relative):
    path = root / relative
    if not path.resolve().is_relative_to(root) or path.is_symlink():
        raise ValueError("Unsafe archive path")
    return path


def write_edition(output, files, originals, day, public):
    """Serialize writers during the short commit step, after fetching and editing."""
    output.mkdir(parents=True, exist_ok=True)
    with ExitStack() as lock, ExitStack() as undo:
        directory = os.open(output, os.O_RDONLY | os.O_DIRECTORY)
        lock.callback(os.close, directory)
        fcntl.flock(directory, fcntl.LOCK_EX)
        for name, body in files.items():
            path = destination(output, name)
            current = path.read_bytes() if path.exists() else None
            if current == body.encode("utf-8"):
                continue
            if current != originals.get(name):
                raise ValueError(f"Archive changed while editing: {name}. Retry with the current files.")
            atomic_write(path, body)
            if current is None:
                undo.callback(path.unlink, missing_ok=True)
            else:
                undo.callback(atomic_write, path, current.decode("utf-8"))
        if public:
            errors = check.public_edition_errors(output, day)
            if errors:
                raise ValueError("\n".join(errors))
        undo.pop_all()


def show_feed_coverage(root, day, *, wechat_only=False):
    config = json.loads((root / "config/feeds.json").read_text(encoding="utf-8"))
    with sqlite3.connect((root / ".state/news.sqlite3").as_uri() + "?mode=ro", uri=True) as db:
        states = {row[0]: row[1:] for row in db.execute("SELECT source,last_attempt,error FROM feed_state")}
    ok, failed, missing = [], [], []
    for feed in config:
        if wechat_only and feed.get("type") != "wechat":
            continue
        name = feed["id"]
        if name not in states:
            missing.append(name)
            continue
        last, error = states[name]
        checked = brief.timestamp(last)
        if checked is None or checked.astimezone(brief.SHANGHAI).date() != day:
            missing.append(name)
        elif error:
            failed.append(name)
        else:
            ok.append(name)
    source_names = {f["id"]: f["name"] for f in config if f.get("type") == "wechat"}
    def names(group):
        return ", ".join(editorial.safe_text(source_names.get(n) or SOURCES.get(n, n)) for n in group) or "none"
    return (f"Feeds fetched successfully: {names(ok)}.\n\n"
            f"Failed feeds: {names(failed)}. No recorded attempt on this date: {names(missing)}.")


def source_link(item):
    return f"[Original source]({editorial.public_url(item['url'])})"


def make_entry(item, editing, coverage, card):
    s = editorial.safe_text
    quote_text = s(editing["quote"])
    summary = s(editing["summary"])
    if editing["mode"] == "source excerpt" and quote_text:
        summary += " “" + quote_text + "”"
    headline = s(editing["headline"])
    why = s(editing["why"])
    mode = editing["mode"]
    provider = SOURCES.get(item["source"], s(item["source"]))
    if item["source"] == "proceedings":
        provider = f"{item['venue']} {item['venue_year']}"
    published_line = ""
    if item["source"].startswith("wechat-"):
        provider = "WeChat"
        published = brief.timestamp(item["published"])
        if published:
            published_line = f"Published {published.astimezone(brief.SHANGHAI).date()}\n\n"
    fields = {k: item[k] for k in ("id", "updated", "published", "source", "url")}
    if item["source"] == "proceedings":
        fields.update(venue=item["venue"], venue_year=item["venue_year"], paper_title=item["title"],
                      paper_topics=item["topics"])
    fields["coverage"] = coverage
    meta = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in fields.items())
    evidence = "The original material was not independently reproduced."
    if editing.get("reviewed_evidence"):
        evidence = "Technical review by Codex. " + evidence
    elif quote_text and mode == "local model":
        evidence = f"Supporting source text: “{quote_text}”. {evidence}"
    elif mode == "metadata":
        evidence = "The available metadata supports discovery only."
    links = f"[Source note](../{card}) · {source_link(item)}"
    original_title = s(item["title"])
    body = (f"---\n{meta}\n---\n\n# {headline}\n\n"
            f"Original title: {original_title}\n\n## Summary\n\n{summary}\n\n"
            f"## Why read it\n\n{why}\n\n## Evidence and limits\n\n"
            f"Coverage: {coverage}. Editorial method: {mode}. {evidence} {source_link(item)}\n")
    block = (f"## {headline}\n\n{published_line}{summary}\n\n{why} "
             f"*{provider}; {coverage.lower()}; {mode}.* {links}\n")
    outline = technical_evidence.outline_markdown(editing.get("outline", []))
    if outline:
        body = body.replace("\n## Evidence and limits\n", "\n" + outline + "\n\n## Evidence and limits\n", 1)
        block += "\n" + outline + "\n"
    if editing.get("metrics"):
        body += "\n## Source-reported measurements\n\n"
        for row in editing["metrics"]:
            baseline = s(row["baseline"])
            unit = s(row["unit"])
            comparison = f"{row['value']} {unit} compared with {baseline}"
            if "baseline_value" in row:
                comparison = f"{baseline} {row['baseline_value']} {unit}, optimized {row['value']} {unit}"
            body += (f"- **{s(row['label'])}** · {comparison}. {s(row['conditions'])} "
                     f"[Evidence]({editorial.public_url(row['source_url'])})\n")
    if editing.get("figures"):
        body += "\n## Figures in the source\n\n"
        for figure in editing["figures"]:
            body += (f"- [{s(figure['label'])}]({editorial.public_url(figure['source_url'])}) · "
                     f"{s(figure['description'])}\n")
    if item.get("previous_card"):
        previous = posixpath.relpath(item["previous_card"], posixpath.dirname(card))
        body += f"\n[Previous revision]({quote(previous)})\n"
    return body, block


def add_evidence(root, files, originals, topic, item, editing, card, day):
    slug, question = TOPICS[topic]
    relative = f"topics/{slug}.md"
    path = destination(root, relative)
    current = files.get(relative)
    if current is None:
        originals[relative] = path.read_bytes() if path.exists() else None
        current = originals[relative].decode("utf-8") if originals[relative] is not None else (
            f"---\nid: {json.dumps(slug)}\n---\n\n# {question}\n\n## Evidence by date\n\n"
            f"{MARK}\n\n## Reader notes\n")
    # Only pages with the explicit insertion point accept machine additions.
    if MARK not in current or card in current:
        return None
    note = editorial.safe_text(editing["summary"])
    entry = (f"- **{day}.** {note} [Source note](../{card}) · {source_link(item)}\n\n")
    files[relative] = current.replace(MARK, entry + MARK, 1)
    return relative


def published_selection(root, day):
    """Re-edit exactly the archived shortlist, provided its feed revisions are still cached."""
    relative = f"digests/{day}.md"
    text = (root / relative).read_text(encoding="utf-8")
    links = re.findall(r"\[Source note\]\(\.\./(sources/[\w./-]+\.md)\)", text)
    if not links or len(links) > brief.MAX_ITEMS or len(links) != len(set(links)):
        raise ValueError("Unsupported published edition: expected unique generated source-note links")
    patterns = brief.topic_patterns(json.loads((root / "config/interests.json").read_text(encoding="utf-8")))
    candidates = []
    with sqlite3.connect((root / ".state/news.sqlite3").as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        for card in links:
            meta = metadata(destination(root, card).read_text(encoding="utf-8"))
            if source_path(day, meta) != card:
                raise ValueError("Published preview accepts only generated source-note paths")
            if meta["source"] == "proceedings":
                paper = {k: meta[k] for k in ("id", "url", "updated", "published", "source", "venue", "venue_year")}
                paper.update(topics=json.loads(meta["paper_topics"]), title=meta["paper_title"], summary="",
                             venue_year=int(meta["venue_year"]))
                candidates.append(paper)
                continue
            row = db.execute("SELECT * FROM items WHERE id=?", (meta["id"],)).fetchone()
            if row is None or any((row[k] or "") != meta[k] for k in ("updated", "published", "source", "url")):
                raise ValueError(f"Archived revision missing or changed in the feed cache: {meta['id']}")
            data = {k: row[k] or "" for k in ("id", "title", "url", "source", "updated", "published", "summary")}
            search = brief.normalized_text(" ".join(data[k] for k in ("title", "summary", "source")))
            data["topics"] = [label for label, terms in patterns.items() if any(t.search(search) for t in terms)]
            candidates.append(data)
    return {"status": "ready", "digest": relative, "candidates": candidates}


def generate(root, day, model=None, preview=None, published_preview=False, *, wechat_preview=False,
             preview_source="", public=False):
    root = root.resolve()
    if model:
        editorial.model_url(model)
    output = preview.resolve() if preview is not None else root
    if preview is not None and (output == root or output.is_relative_to(root) or root.is_relative_to(output)):
        raise ValueError("Use a separate directory outside the archive for previews")
    if preview is not None and output.exists() and any(output.iterdir()):
        raise ValueError("Use an empty preview directory")
    if published_preview and preview is None:
        raise ValueError("--published-preview requires a separate --preview directory")
    if wechat_preview and preview is None:
        raise ValueError("--wechat-preview requires a separate --preview directory")
    if wechat_preview and published_preview:
        raise ValueError("Choose either the WeChat shortlist or the published shortlist")
    if preview_source and not published_preview:
        raise ValueError("--preview-source requires --published-preview")
    report = (published_selection(root, day) if published_preview
              else brief.select(root, day, ignore_existing=preview is not None, wechat_preview=wechat_preview,
                                accept_url=build_pages.original if public else None))
    if preview_source:
        selected = [item for item in report["candidates"] if item["id"] == preview_source]
        if len(selected) != 1:
            raise ValueError("The source ID must identify one item in the published shortlist")
        report = dict(report, candidates=selected)
    return archive_selected(root, day, report, model=model, preview=preview, published_preview=published_preview,
                            wechat_preview=wechat_preview, public=public)


def archive_selected(root, day, report, *, model=None, preview=None, published_preview=False,
                     wechat_preview=False, public=False, reviewed=None):
    """Use the same writer and public projection checks for generated and reviewed editions."""
    output = preview.resolve() if preview is not None else root
    relative = report["digest"]
    result = {"status": report["status"], "digest": relative, "candidates": 0, "methods": {}, "deep": [],
              "deferred_wechat": 0, "deferred_public": report.get("deferred_public", [])}
    if report["status"] != "ready":
        return result
    coverage_text = show_feed_coverage(root, day, wechat_only=wechat_preview)
    files, originals, blocks, related, counts = {}, {}, [], set(), Counter()
    heading = f"# AI infrastructure reading brief · {day}\n\n"
    for item in report["candidates"]:
        card = source_path(day, item)
        coverage, editing = editorial.edit(item, model) if reviewed is None else reviewed[item["id"]]
        if item["source"] == "proceedings" and editing["mode"] == "metadata":
            result.setdefault("deferred_papers", []).append(item["id"])
            continue
        if (preview is None or public) and item["source"].startswith("wechat-") and editing["mode"] == "metadata":
            # Only a committed card marks this revision published. Leave it eligible
            # for another attempt while it still falls inside the selection window.
            result["deferred_wechat"] += 1
            continue
        edition_slug = day.isoformat()
        # A benchmark replay must not give the model credit for a human editor's measurements.
        evidence = {} if published_preview else technical_evidence.load_evidence(root, item["url"], edition_slug)
        supplement = None
        if evidence and preview is None:
            if reviewed is not None:
                raise ValueError(f"Existing evidence for {item['id']} requires a separate review")
            # Source cards, digest and Pages must use the same curated revision.
            editing = dict(editing, outline=evidence.get("outline", []), metrics=evidence.get("metrics", []),
                           figures=evidence.get("figures", []))
        else:
            if reviewed is not None:
                supplement = technical_evidence.serialize(output, editing["reviewed_evidence"], edition_slug)
            else:
                supplement = technical_evidence.supplement(output, item, coverage, editing, edition_slug)
            if supplement:
                evidence_path, evidence_json = supplement
                if preview is not None and evidence:
                    # Preserve reviewed tables and formulas in the isolated preview. Its
                    # outline is generated afresh and can be checked against its own sidecar.
                    generated = json.loads(evidence_json)
                    combined = {**evidence, **generated}
                    if not editing.get("outline"):
                        combined.pop("outline", None)
                    evidence_json = json.dumps(combined, ensure_ascii=False, indent=2) + "\n"
            elif editing.get("outline"):
                editing = dict(editing, outline=[], metrics=[], figures=[])
        if editing["headline"].casefold() in build_pages.END:
            editing = dict(editing, headline=f'{SOURCES.get(item["source"], "Article")} — {editing["headline"]}')
        body, block = make_entry(item, editing, coverage, card)
        # One rejected entry must not block valid articles or leave an orphaned
        # card that suppresses a future retry. Reuse the actual publication parser.
        if public and build_pages.parse_edition(heading + block, day) is None:
            result["deferred_public"].append(item["id"])
            continue
        if supplement:
            files[evidence_path] = evidence_json
        files[card] = body
        blocks.append(block)
        counts[editing["mode"]] += 1
        if editing.get("deep"):
            result["deep"].append({"id": item["id"], "points": len(editing["outline"]),
                                   "metrics": len(editing.get("metrics", []))})
        if (editing["mode"] in {"local model", "editorial review"} and (editing["quote"] or editing.get("outline"))
                and coverage != "Title and link only"):
            for topic in item.get("topics", []):
                if topic in TOPICS:
                    path_key = add_evidence(output, files, originals, topic, item, editing, card, day)
                    if path_key:
                        related.add(path_key)
                    break
    if published_preview and public and len(blocks) != len(report["candidates"]):
        raise ValueError("Published preview could not reproduce the complete shortlist")
    if reviewed is not None and len(blocks) != len(report["candidates"]):
        raise ValueError(f"Cannot publish an incomplete review: {result['deferred_public']}")
    if not blocks:
        result["status"] = "deferred"
        return result
    text = heading + "\n".join(blocks)
    if related:
        text += "\n## Related reading\n\n"
        for relative_topic in sorted(related):
            question = next(q for slug, q in TOPICS.values() if relative_topic == f"topics/{slug}.md")
            text += f"- [{question}](../{relative_topic})\n"
    older = f"{day}.first.md"
    if (output / "digests" / older).is_file():
        text += f"\n[First edition]({older})\n"
    methods = ", ".join(f"{n} {name}" for name, n in sorted(counts.items()))
    if any(item["source"] == "proceedings" for item in report["candidates"]):
        coverage_text += ("\n\nConference reading comes from the proceedings catalog. "
                          "The venue year identifies the edition of the conference.")
    text += (f"\n## Coverage\n\n{coverage_text}\n\n"
             f"Editorial methods: {methods}. Source claims are attributed to their publishers.\n")
    files[relative] = text  # the digest acts as the completion marker, so write it last
    write_edition(output, files, originals, day, public)
    result.update(status="written", candidates=len(blocks), methods=dict(counts))
    if reviewed is not None:
        result["files"] = list(files)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=datetime.now(brief.SHANGHAI).date())
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--preview", type=Path, metavar="EMPTY_DIR",
                        help="Write the next unarchived candidates to a separate empty directory")
    parser.add_argument("--published-preview", action="store_true",
                        help="With --preview, reuse the same published bot edition's cached input revisions")
    parser.add_argument("--preview-source", default="", help="Limit a published preview to one source ID")
    parser.add_argument("--wechat-preview", action="store_true",
                        help="With --preview, reselect eligible WeChat articles even after publication")
    parser.add_argument("--public", action="store_true",
                        help="Defer candidates that cannot appear on the public reading site")
    parser.add_argument("--model-url", default=os.environ.get("NEWS_MODEL_URL"),
                        help="Loopback llama.cpp chat completion endpoint")
    args = parser.parse_args()
    try:
        result = generate(args.root, args.date, args.model_url, args.preview, args.published_preview,
                          wechat_preview=args.wechat_preview, preview_source=args.preview_source, public=args.public)
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"edition: {error}\n")
    json.dump(result, sys.stdout, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
