"""Plain text accepted by the public English archive."""

import html
import re
import unicodedata
from urllib.parse import unquote


UNSAFE = re.compile(
    r"[<>\[\]`@＠\\]|(?:[a-z][a-z\d+.\-]*:(?://|/)|\b(?:mailto|javascript|data|file):)|"
    r"(?:^|[\s(])(?:~?/[^\s]|\.\.?/)|\b(?:localhost|www\.)|\b(?:\d{1,3}\.){3}\d{1,3}\b|"
    r"\b[\w-]+\.[a-z]{2,}(?:[/?#:]|\b)|\b(?:digests|sources|topics|inbox)/|"
    r"\b[A-Z]:[\\/]|(?<!\w)#\d+|(?:\*\*|__|<!--|-->)", re.I)
LANGUAGE = re.compile(r"[\u3400-\u9fff\u3040-\u30ff]")
CODE_NAMES = re.compile(r"(?<![\w./:@-])(?:llama\.cpp|torch\.(?:compile|export|cuda\.graph|distributed))"
                        r"(?=$|[\s,;)]|\.(?=\s|$))")


def plain(raw):
    # Only unescape the literal punctuation that our editorial writer emits.
    value = re.sub(r"\\([*_!|~#])", r"\1", html.unescape(raw)).strip()
    if (not value or len(value) > 2400 or LANGUAGE.search(value) or not re.search("[A-Za-z]", value)
            or any(unicodedata.category(c).startswith("C") for c in value)):
        return None
    # Inspect decoded forms too, without putting those forms back into the published text.
    inspect = unicodedata.normalize("NFKC", value)
    for _ in range(3):
        if UNSAFE.search(CODE_NAMES.sub("codeSymbol", inspect)):
            return None
        decoded = html.unescape(unquote(inspect))
        if decoded == inspect:
            return value
        inspect = decoded
    return None
