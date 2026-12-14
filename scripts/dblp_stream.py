"""Extract recent proceedings metadata from the public DBLP XML snapshot in bounded memory."""

import argparse
import gzip
import html
import json
from pathlib import Path
import re


# Match the exact main proceedings or journal issue downstream.
STREAMS = {
    "conf/osdi", "conf/nsdi", "conf/asplos", "conf/iclr", "conf/mlsys", "conf/isca",
    "conf/cgo", "conf/supercomputer", "conf/sc", "conf/sigmod", "conf/vldb",
    "conf/pldi", "journals/pacmpl", "journals/pacmmod", "journals/pvldb",
    "conf/sosp", "conf/eurosys", "conf/usenix", "conf/fast", "conf/hpca", "conf/micro",
    "conf/ppopp", "conf/sigcomm", "conf/nips", "conf/icml",
}
START = re.compile(rb'<(inproceedings|article)\s[^>]*?\bkey="((?:conf|journals)/[^"/]+)/([^"]+)"')
FIELDS = re.compile(r"<(title|booktitle|year|ee|crossref|volume|number|journal|url)(?: [^>]*)?>(.*?)</\1>", re.S)
MAX_RECORD = 512 * 1024


def records(stream, min_year):
    """DBLP records can span chunks and multiple records may share a physical line."""
    carry = b""
    while True:
        block = stream.read(4 * 1024 * 1024)
        data = carry + block
        cut = max(0, data.rfind(b"<")) if block else len(data)
        for match in START.finditer(data):
            venue = match[2].decode("ascii")
            if venue not in STREAMS:
                continue
            end = data.find(b"</" + match[1] + b">", match.end())
            if end < 0:
                if not block or len(data) - match.start() > MAX_RECORD:
                    raise ValueError("Truncated or oversized DBLP record")
                cut = match.start()
                break
            entry = data[match.start():end].decode("iso-8859-1")
            if 'publtype="withdrawn"' in entry or 'publtype="informal"' in entry or "<author" not in entry:
                continue
            fields = {}
            for name, raw in FIELDS.findall(entry):
                value = " ".join(html.unescape(re.sub(r"<[^>]*>", "", raw)).split())
                if name == "ee":
                    fields.setdefault("links", []).append(value)
                else:
                    fields[name] = value
            if not fields.get("year", "").isdigit() or int(fields["year"]) < min_year or not fields.get("title"):
                continue
            yield dict(fields, key=venue + "/" + match[3].decode("iso-8859-1"))
        if not block:
            break
        carry = data[cut:]
        if len(carry) > MAX_RECORD:
            raise ValueError("Unexpected DBLP XML format")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--min-year", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    count = 0
    with gzip.open(args.snapshot, "rb") as source, args.output.open("w", encoding="utf-8") as out:
        for item in records(source, args.min_year):
            print(json.dumps(item, ensure_ascii=False), file=out)
            count += 1
    if not count:
        raise SystemExit("Empty DBLP snapshot")
    print(f"Extracted {count} recent bibliographic records.")
