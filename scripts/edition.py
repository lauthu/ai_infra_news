"""Create a source-grounded English AI infrastructure edition from collected feed items."""

import argparse
from collections import Counter
from datetime import date, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

if __package__:
    from . import brief, editorial
else:
    import brief
    import editorial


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


def source_path(day, item):
    if not re.fullmatch(r"[a-f0-9]{24}", item["id"]):
        raise ValueError("Invalid collector item ID")
    rev = hashlib.sha256(item["updated"].encode()).hexdigest()[:8]
    return f"sources/{day:%Y-%m}/{day}-{item['id']}-{rev}.md"


def show_feed_coverage(root, day):
    config = json.loads((root / "config/feeds.json").read_text(encoding="utf-8"))
    with sqlite3.connect((root / ".state/news.sqlite3").as_uri() + "?mode=ro", uri=True) as db:
        states = {row[0]: row[1:] for row in db.execute("SELECT source,last_attempt,error FROM feed_state")}
    ok, failed, missing = [], [], []
    for feed in config:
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
    def names(group):
        return ", ".join(SOURCES.get(n, editorial.safe_text(n)) for n in group) or "none"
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
    fields = {k: item[k] for k in ("id", "updated", "published", "source", "url")}
    fields["coverage"] = coverage
    meta = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in fields.items())
    evidence = "The original material was not independently reproduced."
    if quote_text and mode == "local model":
        evidence = f"Supporting source text: “{quote_text}”. {evidence}"
    elif mode == "metadata":
        evidence = "The available metadata supports discovery only."
    links = f"[Source note](../{card}) · {source_link(item)}"
    original_title = s(item["title"])
    body = (f"---\n{meta}\n---\n\n# {headline}\n\n"
            f"Original title: {original_title}\n\n## Summary\n\n{summary}\n\n"
            f"## Why read it\n\n{why}\n\n## Evidence and limits\n\n"
            f"Coverage: {coverage}. Editorial method: {mode}. {evidence} {source_link(item)}\n")
    block = (f"## {headline}\n\n{summary}\n\n{why} "
             f"*{provider}; {coverage.lower()}; {mode}.* {links}\n")
    return body, block


def add_evidence(root, files, topic, item, editing, card, day):
    slug, question = TOPICS[topic]
    relative = f"topics/{slug}.md"
    path = destination(root, relative)
    current = files.get(relative)
    if current is None:
        current = path.read_text(encoding="utf-8") if path.exists() else (
            f"---\nid: {json.dumps(slug)}\n---\n\n# {question}\n\n## Evidence by date\n\n"
            f"{MARK}\n\n## Reader notes\n")
    # Only pages with the explicit insertion point accept machine additions.
    if MARK not in current or card in current:
        return None
    note = editorial.safe_text(editing["summary"])
    entry = (f"- **{day}.** {note} [Source note](../{card}) · {source_link(item)}\n\n")
    files[relative] = current.replace(MARK, entry + MARK, 1)
    return relative


def generate(root, day, model=None, preview=None):
    root = root.resolve()
    if model:
        editorial.model_url(model)
    output = preview.resolve() if preview is not None else root
    if preview is not None and (output == root or output.is_relative_to(root) or root.is_relative_to(output)):
        raise ValueError("Use a separate directory outside the archive for previews")
    if preview is not None and output.exists() and any(output.iterdir()):
        raise ValueError("Use an empty preview directory")
    report = brief.select(root, day, ignore_existing=preview is not None)
    relative = report["digest"]
    result = {"status": report["status"], "digest": relative, "candidates": 0, "methods": {}}
    if report["status"] != "ready":
        return result
    coverage_text = show_feed_coverage(root, day)
    files, blocks, related, counts = {}, [], set(), Counter()
    for item in report["candidates"]:
        card = source_path(day, item)
        path = destination(output, card)
        coverage, editing = editorial.edit(item, model)
        body, block = make_entry(item, editing, coverage, card)
        if path.exists() and path.read_text(encoding="utf-8") != body:
            raise ValueError(f"Unpublished source note differs from this run: {card}. Preserve it before retrying.")
        files[card] = body
        blocks.append(block)
        counts[editing["mode"]] += 1
        if editing["mode"] == "local model" and editing["quote"] and coverage != "Title and link only":
            for topic in item.get("topics", []):
                if topic in TOPICS:
                    path_key = add_evidence(output, files, topic, item, editing, card, day)
                    if path_key:
                        related.add(path_key)
                    break
    text = f"# AI infrastructure reading brief · {day}\n\n" + "\n".join(blocks)
    if related:
        text += "\n## Related reading\n\n"
        for relative_topic in sorted(related):
            question = next(q for slug, q in TOPICS.values() if relative_topic == f"topics/{slug}.md")
            text += f"- [{question}](../{relative_topic})\n"
    older = f"{day}.zh.md"
    if (output / "digests" / older).is_file():
        text += f"\n[Earlier Chinese edition]({older})\n"
    methods = ", ".join(f"{n} {name}" for name, n in sorted(counts.items()))
    text += (f"\n## Coverage\n\n{coverage_text}\n\n"
             f"Editorial methods: {methods}. Source claims are attributed to their publishers.\n")
    files[relative] = text  # the digest acts as the completion marker, so write it last
    paths = [(destination(output, name), body) for name, body in files.items()]
    for path, body in paths:
        atomic_write(path, body)
    result.update(status="written", candidates=len(blocks), methods=dict(counts))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=datetime.now(brief.SHANGHAI).date())
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--preview", type=Path, metavar="EMPTY_DIR",
                        help="Write the next unarchived candidates to a separate empty directory")
    parser.add_argument("--model-url", default=os.environ.get("NEWS_MODEL_URL"),
                        help="Loopback llama.cpp chat completion endpoint")
    args = parser.parse_args()
    try:
        result = generate(args.root, args.date, args.model_url, args.preview)
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"edition: {error}\n")
    json.dump(result, sys.stdout, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
