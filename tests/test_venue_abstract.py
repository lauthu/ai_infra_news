import io
import json
import unittest
from email.message import Message
from unittest.mock import patch

from scripts import editorial, venue_abstract


TITLE = "GPU caching for inference"
ABSTRACT = "We present a scheduler that reuses cache blocks during inference."
ITEM = {"source": "proceedings", "title": TITLE, "id": "a" * 24,
        "url": "https://www.usenix.org/conference/osdi26/presentation/lee",
        "summary": "This unverified description must never become a source excerpt."}
DOI = "10.1145/3779212.3790135"
CROSSREF = "https://api.crossref.org/works/" + DOI
HASH = "f" * 32 + "-Abstract-Conference.html"
PAPER = f'<meta name="citation_title" content="{TITLE}"><p class="paper-abstract"><p>{ABSTRACT}</p></p>'


def crossref(**changes):
    work = {"DOI": DOI, "title": [TITLE], "abstract": f"<jats:p>{ABSTRACT}</jats:p>", **changes}
    return json.dumps({"status": "ok", "message": work})


class VenueAbstractTests(unittest.TestCase):
    def reply(self, url, markup, *, media="text/html", status=200):
        response = io.BytesIO(markup.encode())
        response.headers = Message()
        response.headers["Content-Type"] = media
        response.status = status
        response.geturl = lambda: url
        context = patch.object(venue_abstract, "build_opener")
        opener = context.start().return_value
        self.addCleanup(context.stop)
        opener.open.return_value = response
        return opener.open

    def test_explicit_abstract_bound_to_each_paper(self):
        usenix = (f'<meta name="citation_title" content="{{GPU}} caching for inference.">'
                  f'<h1 id="page-title">{TITLE}</h1><div class="field-name-field-paper-description">'
                  f'<div class="field-label">Abstract:</div><div>{ABSTRACT}</div></div>')
        examples = [
            (ITEM["url"], usenix),
            (ITEM["url"].replace("osdi", "nsdi"), usenix),
            ("https://proceedings.mlsys.org/paper_files/paper/2026/hash/" + HASH, PAPER),
            ("https://proceedings.iclr.cc/paper_files/paper/2026/hash/" + HASH, PAPER),
            ("https://papers.nips.cc/paper_files/paper/2025/hash/" + HASH, PAPER),
            ("https://proceedings.mlr.press/v267/lee25.html",
             f'<meta name="citation_title" content="{TITLE}"><div class="abstract">{ABSTRACT}</div>'),
            ("https://iclr.cc/virtual/2026/poster/123",
             f'<h1 class="event-title">{TITLE}</h1><div class="abstract-text-inner"><p>{ABSTRACT}</p></div>'),
            ("https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap287.html",
             f'<span class="var-sub_title">{TITLE}</span><span class="var-main_text_with_paragraphs">{ABSTRACT}</span>'),
        ]
        for url, markup in examples:
            with self.subTest(url=url):
                request = self.reply(url, markup + "<p>Unrelated program text.</p>")
                self.assertEqual(editorial.passage(dict(ITEM, url=url)), ("Publisher abstract", ABSTRACT))
                request.assert_called_once()
                self.assertEqual(request.call_args.args[0].full_url, url)
                self.assertEqual(request.call_args.kwargs["timeout"], 8)

    def test_crossref_requires_doi_and_title(self):
        item = dict(ITEM, url="https://doi.org/" + DOI)
        request = self.reply(CROSSREF, crossref(abstract="<jats:p>" + ABSTRACT.replace(
            "cache", "<jats:italic>cache</jats:italic>") + "</jats:p>"), media="application/json")
        coverage, result = editorial.edit(item, None)
        self.assertEqual((coverage, result["mode"], result["quote"]),
                         ("Publisher abstract", "source excerpt", ABSTRACT))
        self.assertEqual(request.call_args.args[0].full_url, CROSSREF)
        for bad in [crossref(DOI=DOI + "0"), crossref(title=[TITLE + " II"]), crossref(abstract=None),
                    '{"status":"error"}', "not JSON"]:
            self.reply(CROSSREF, bad, media="application/json")
            self.assertEqual(editorial.passage(item), ("Title and link only", ""))

    def test_invalid_fields_never_expose_description_or_invoke_model(self):
        url = "https://proceedings.mlsys.org/paper_files/paper/2026/hash/" + HASH
        description = f'<meta name="description" content="{ABSTRACT}"><p>{ABSTRACT}</p>'
        with patch.object(editorial, "infer", side_effect=AssertionError):
            for markup in [description, PAPER.replace(TITLE, "Another paper"), PAPER + PAPER,
                           PAPER.replace(ABSTRACT, "<script>" + ABSTRACT + "</script>"),
                           PAPER.replace("</p></p>", ""), PAPER + "a" * venue_abstract.MAX_BYTES]:
                self.reply(url, markup)
                coverage, result = editorial.edit(dict(ITEM, url=url), "unused")
                self.assertEqual((coverage, result["mode"], result["quote"]), ("Title and link only", "metadata", ""))

    def test_no_redirect_or_unapproved_network_fetch(self):
        with patch.object(venue_abstract, "build_opener", side_effect=AssertionError):
            for url in ["https://www.usenix.org.evil.org/conference/osdi26/presentation/lee",
                        "https://doi.org/10.1145/../../other", "https://openreview.net/forum?id=abcdef123",
                        "https://www.vldb.org/pvldb/vol20/p1-lee.pdf"]:
                self.assertEqual(editorial.passage(dict(ITEM, url=url)), ("Title and link only", ""))
        with self.assertRaises(ValueError):
            venue_abstract._NoRedirect().redirect_request(None, None, 302, "", {}, ITEM["url"])
        for url, media, status in [(ITEM["url"] + "-other", "text/html", 200),
                                   (ITEM["url"], "application/pdf", 200), (ITEM["url"], "text/html", 404)]:
            self.reply(url, PAPER, media=media, status=status)
            self.assertEqual(editorial.passage(ITEM), ("Title and link only", ""))
        with patch.object(venue_abstract, "build_opener", side_effect=TimeoutError):
            self.assertEqual(editorial.passage(ITEM), ("Title and link only", ""))
