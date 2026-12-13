import unittest

from scripts import article_passages


URL = "https://example.org/post"


class ArticlePassagesTest(unittest.TestCase):
    def test_overview_and_section_keep_distinct_comparison_conditions(self):
        markup = """
        <main>
          <article><p>Unrelated card about another article shown on this page.</p></article>
          <article>
            <h2 id="overview">TL;DR</h2>
            <p>At fixed p90 latency we measured 2× the tokens/s of the unsharded baseline.</p>
            <p>Peak speed was 300 tokens/s.</p>
            <figure><img src="ignored.png"><figcaption>Figure 1. Batch size 8 per GPU.</figcaption></figure>
            <section id="cache"><h2>Memory placement</h2>
            <p>Each rank fetches remote blocks while the previous layer runs to hide copy latency.</p>
            <ul><li>Cache grows from 8 to 16 GiB.</li></ul></section>
            <h2>7 References</h2>
            <p>This reference to an unrelated benchmark reports a 20× speedup.</p>
          </article>
        </main>
        """
        results = article_passages.select(markup, URL + "#old")
        self.assertEqual([p["source_url"] for p in results], [URL + "#overview", URL + "#cache"])
        self.assertEqual(results[0]["text"].splitlines(), [
            "At fixed p90 latency we measured 2× the tokens/s of the unsharded baseline.",
            "Peak speed was 300 tokens/s.",
            "Figure 1. Batch size 8 per GPU.",
        ])
        self.assertEqual(results[1]["heading"], "Memory placement")
        self.assertIn("hide copy latency", results[1]["text"])
        self.assertIn("8 to 16 GiB", results[1]["text"])
        self.assertNotIn("20×", str(results))

    def test_abstract_and_inline_math_do_not_fuse_or_duplicate_operands(self):
        markup = r"""
        <article>
          <div class="ltx_abstract" id="abstract1">
          <p>The verified scheduler is 2<math alttext="\times"><mo>×</mo></math> faster than the serial scheduler.</p>
          </div>
          <section id="S2"><h2>2 Algorithm</h2>
          <p>Use <math alttext="N_{i}"><annotation>duplicate</annotation></math> slots for each worker in the batch.</p>
          <p>Peak is <math></math> ms. We schedule independent requests first to overlap their GPU transfers.</p>
          <p>Hidden value <img src="missing-equation.png"> is at most 3 ms.</p>
          </section>
          <footer><p>Another result at 120 tokens/s, mentioned in a newsletter.</p></footer>
        </article>
        """
        results = article_passages.select(markup, URL)
        self.assertEqual(results[0], {
            "heading": "Abstract", "source_url": URL + "#abstract1",
            "text": "The verified scheduler is 2× faster than the serial scheduler.",
        })
        self.assertEqual(results[1]["text"].splitlines(), [
            "Use $N_{i}$ slots for each worker in the batch.",
            "We schedule independent requests first to overlap their GPU transfers.",
        ])

    def test_article_lead_and_noise(self):
        self.assertEqual(article_passages.select("<p>Some generic html.</p>", URL), [])
        result = article_passages.select("""
        <article>
          <nav><p>Navigation item that should never show up in the source passages.</p></nav>
          <p>We analyze parallel inference on a system with memory shared between workers.</p>
          <script>Fake content from a script that does not belong in the text.</script>
          <h2 id="unsafe#fragment">Methods</h2>
          <p>Separate the two stages to keep read traffic off the critical path.</p>
          <h2>Related work</h2><h3>Other systems</h3>
          <p>The latest reports concern a different set of systems and workloads.</p>
        </article>""", URL)
        self.assertEqual([p["source_url"] for p in result], [URL, URL])
        self.assertEqual(result[0]["text"], "We analyze parallel inference on a system with memory shared between workers.")
        self.assertEqual(result[1]["text"], "Separate the two stages to keep read traffic off the critical path.")

    def test_budget_keeps_mechanisms_and_results_in_document_order(self):
        sentence = "The GPU overlaps cache traffic with kernel execution to reduce decode latency by 18%."
        markup = (
            "<article><h2>Abstract</h2><p>We measure memory and compute across several configurations.</p>"
            "<h2>System design</h2><h3>Rank placement</h3>"
            f"<p>{sentence}</p>"
            "<h2>Evaluation</h2><h3>Experimental setup</h3>"
            f"<p>{sentence}</p>" +
            "".join(f'<h3 id="S{i}">Case {i}</h3><p>{(sentence + " ") * 50}</p>' for i in range(20)) +
            f"<h3>End-to-end results</h3><p>{sentence}</p></article>"
        )
        results = article_passages.select(markup, URL)
        self.assertEqual(len(results), 10)
        self.assertEqual([p["heading"] for p in results[:3]], ["Abstract", "Rank placement", "Experimental setup"])
        self.assertEqual(results[-1]["heading"], "End-to-end results")
        self.assertLessEqual(sum(len(value) for p in results for value in p.values()), 20_000)
        for p in results[1:]:
            self.assertTrue(p["text"].endswith(sentence))
