"""Recognize and normalize public WeChat article links without opening them."""

import base64
import binascii
import re
from urllib.parse import parse_qsl, urlencode, urlsplit


HOST = "mp.weixin.qq.com"
KEYS = ("__biz", "mid", "idx", "sn")
ARTICLE_GATE = re.compile(r"环境异常.{0,60}验证|访问过于频繁|当前访问频繁|完成验证后.{0,12}继续访问|"
                          r"此内容因违规无法查看|此内容已被发布者删除|该内容已被发布者删除|"
                          r"verify (?:that )?you are human|unusual (?:traffic|activity).{0,60}verif", re.I)


def canonical_article(url):
    """Return a clean official article URL, or None for a malformed or non-article link."""
    if not isinstance(url, str) or len(url) > 8192 or re.search(r"[\x00-\x20\x7f\\]", url):
        return None
    try:
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.netloc.lower() != HOST:
            return None
        if re.fullmatch(r"/s/[A-Za-z0-9_-]{1,128}", parts.path):
            return "https://" + HOST + parts.path
        if parts.path != "/s":
            return None
        args = {}
        for key, value in parse_qsl(parts.query, keep_blank_values=True, max_num_fields=128):
            if key in KEYS:
                if key in args:
                    return None
                args[key] = value
        if (set(args) != set(KEYS) or not re.fullmatch(r"[1-9][0-9]{0,19}", args["mid"])
                or not re.fullmatch(r"[1-9][0-9]{0,2}", args["idx"])
                or not re.fullmatch(r"[0-9a-fA-F]{32}", args["sn"])):
            return None
        account = base64.b64decode(args["__biz"], validate=True)
        if not re.fullmatch(rb"[1-9][0-9]{4,14}", account):
            return None
        args["__biz"] = base64.b64encode(account).decode("ascii")
        args["sn"] = args["sn"].lower()
        return "https://" + HOST + "/s?" + urlencode([(key, args[key]) for key in KEYS], safe="=")
    except (ValueError, UnicodeError, binascii.Error):
        return None


def article_biz(url):
    """A short WeChat link does not identify its account without an external mapping."""
    clean = canonical_article(url)
    if clean:
        return dict(parse_qsl(urlsplit(clean).query)).get("__biz")
    return None
