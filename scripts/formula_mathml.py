"""Build native MathML for static reading pages. The JSON index keeps source notation."""

import html
import re
from functools import lru_cache
from xml.etree import ElementTree as ET


MATHML = "http://www.w3.org/1998/Math/MathML"
ELEMENTS = frozenset("""
    math mrow mi mn mo mtext mspace ms mfrac msqrt mroot msub msup msubsup munder
    mover munderover mmultiscripts mprescripts none mtable mtr mtd mstyle mpadded
    mphantom menclose
""".split())
ARITY = {"mfrac": 2, "mroot": 2, "msub": 2, "msup": 2, "munder": 2, "mover": 2,
         "msubsup": 3, "munderover": 3}
ATTRIBUTES = frozenset("""
    display displaystyle scriptlevel mathvariant stretchy fence separator symmetric
    minsize maxsize largeop movablelimits form lspace rspace accent accentunder
    width height depth linethickness notation rowalign columnalign rowspacing
    columnspacing columnlines rowlines frame align columnspan rowspan
""".split())


@lru_cache(maxsize=512)
def mathml(tex):
    # Search, JSON export and the scheduled collector do not need the Pages dependency.
    try:
        from latex2mathml.converter import convert
    except ImportError as exc:
        raise RuntimeError("Install scripts/requirements-pages.txt to build Pages with formulas.") from exc

    try:
        tree = ET.fromstring(convert(tex, display="block"))
        for node in tree.iter():
            namespace, _, name = node.tag.rpartition("}")
            if namespace != "{" + MATHML or name not in ELEMENTS or node.attrib.keys() - ATTRIBUTES:
                return None
            if name in ARITY and len(node) != ARITY[name]:
                return None
            # Unknown TeX commands are sometimes returned as literal token text.
            if node.text and re.search(r"\\[a-zA-Z]+", node.text):
                return None
            node.tag = name
        tree.set("xmlns", MATHML)
        return ET.tostring(tree, encoding="unicode", short_empty_elements=False)
    except Exception:
        # The converter has separate exceptions for malformed delimiters, operands and
        # unsupported environments. One bad source equation must not suppress an edition.
        return None


def formula_html(formula):
    expression = formula["expression"]
    source = f'<pre><code>{html.escape(expression)}</code></pre>'
    markup = mathml(formula.get("latex", expression))
    if not markup:
        return '<p class="meta">Source notation (typesetting unavailable)</p>' + source
    return (f'<div class="equation">{markup}</div>'
            f'<details class="equation-source"><summary>Source notation</summary>{source}</details>')
