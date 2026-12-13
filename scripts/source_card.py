"""Read archive card frontmatter and derive the filename of a generated revision."""

import hashlib
import json
import re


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
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1].replace("''", "'")
            fields[key] = value
    return fields


def source_path(day, item):
    if not re.fullmatch(r"[a-f0-9]{24}", item["id"]):
        raise ValueError("Invalid collector item ID")
    rev = hashlib.sha256(item["updated"].encode()).hexdigest()[:8]
    return f"sources/{day:%Y-%m}/{day}-{item['id']}-{rev}.md"
