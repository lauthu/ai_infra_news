import io
from email.message import Message
import unittest
from unittest.mock import patch

from scripts import article_passages, chart_labels, editorial


URL = "https://vllm.ai/blog/layouts"


def article(frames):
    return ("<article><h2 id='prefill'>Prefill</h2>"
            "<p>The prefill layout splits dense weights over several GPUs.</p>"
            "<h3 id='decode'>Decode</h3><p>The decode path changes with load and context length.</p>"
            + frames + "</article>")


class Response(io.BytesIO):
    def __init__(self, url, text, mime="text/html"):
        super().__init__(text.encode())
        self.geturl = lambda: url
        self.headers = Message()
        self.headers["Content-Type"] = mime


class ChartLabelsTests(unittest.TestCase):
    def setUp(self):
        opener = patch.object(editorial, "build_opener")
        self.factory = opener.start()
        self.addCleanup(opener.stop)
        self.open = self.factory.return_value.open

    def test_preserves_section_links_and_chart_conditions(self):
        markup = article('<figure><iframe title="7 draft tokens" src="/fig-1.html?v=2"></iframe></figure>')
        markup = markup.replace("</p><h3", '</p><iframe src="fig-2.html"></iframe><h3')
        source = article_passages.select(markup, URL)

        def load(request, timeout):
            self.assertLessEqual(timeout, chart_labels.MAX_SECONDS)
            label = ("Step time 6.61 vs 4.21 ms at batch 1" if "fig-1" in request.full_url
                     else "KV capacity 71.4 vs 129.4 GiB")
            return Response(request.full_url, '<script>const fake = \'<svg aria-label="Wrong 99% estimate from a very long generated script">\';</script>'
                            f'<svg aria-label="{label}"></svg>')

        self.open.side_effect = load
        result = chart_labels.enrich(markup, URL, source)
        self.assertEqual([call.args[0].full_url for call in self.open.call_args_list],
                         ["https://vllm.ai/blog/fig-2.html", "https://vllm.ai/fig-1.html?v=2"])
        self.assertEqual(result[0]["text"], source[0]["text"] + "\nChart: KV capacity 71.4 vs 129.4 GiB")
        self.assertEqual(result[1]["text"], source[1]["text"] +
                         "\nChart (7 draft tokens): Step time 6.61 vs 4.21 ms at batch 1")
        self.assertEqual([r["source_url"] for r in result], [URL + "#prefill", URL + "#decode"])

    def test_only_same_host_https_static_frames_from_selected_sections(self):
        urls = ("http://vllm.ai/x.html", "//other.test/x.html", "https://blog.vllm.ai/x.html",
                "https://user@vllm.ai/x.html", "https://vllm.ai:444/x.html", "https://[bad/x.html",
                "javascript:void(0)", "/api", "data:text/html,hello")
        markup = article("".join(f'<iframe src="{url}"></iframe>' for url in urls) +
                         '<aside><iframe src="/side.html"></iframe></aside>'
                         '<iframe src="/fallback.html" srcdoc="x"></iframe>'
                         '<h3 id="related">Related posts</h3><iframe src="/related.html"></iframe>')
        source = article_passages.select(markup, URL)
        self.assertEqual(chart_labels.enrich(markup, URL, source), source)
        self.open.assert_not_called()
        markup = article('<iframe src="/chart.html"></iframe>')
        self.assertEqual(chart_labels.enrich(markup, URL, source[:1]), source[:1])
        self.assertEqual(chart_labels.enrich(markup, "https://arxiv.org/html/123", source), source)
        self.open.assert_not_called()

    def test_download_budget_redirects_and_failures_leave_original_usable(self):
        markup = article(''.join(f'<iframe src="/{n}.html"></iframe>' for n in (1, 1, 2, 3, 4, 5)))
        source = article_passages.select(markup, URL)
        label = '<svg aria-label="Throughput increased by 12%"></svg>'
        self.open.side_effect = [TimeoutError(), Response("https://other.test/2.html", label),
                                 Response("https://vllm.ai/3.html", label, "application/json"),
                                 Response("https://vllm.ai/4.html", label + " " * chart_labels.MAX_BYTES)]
        self.assertEqual(chart_labels.enrich(markup, URL, source), source)
        self.assertIsInstance(self.factory.call_args.args[0], editorial.NoRedirect)
        self.assertEqual(self.open.call_count, 4)
        self.open.reset_mock()
        with patch.object(chart_labels, "MAX_SECONDS", 0):
            self.assertEqual(chart_labels.enrich(markup, URL, source), source)
        self.open.assert_not_called()

    def test_does_not_clip_measurements_or_exceed_prompt_budget(self):
        markup = article('<iframe src="/chart.html"></iframe>')
        source = article_passages.select(markup, URL)
        label = '<svg aria-label="The kernel took 42.7 µs per layer at high batch"></svg>'
        self.open.return_value = Response("https://vllm.ai/chart.html", label)
        with patch.object(chart_labels, "MAX_CHARS", 30):
            self.assertEqual(chart_labels.enrich(markup, URL, source), source)
        self.open.assert_called_once()


class ChartComparisonTests(unittest.TestCase):
    def test_round_robin_times_preserve_setup_units_and_source_order(self):
        from scripts import technical_evidence
        article = [
            {"source_url": URL + "#steps",
             "text": "Body text 300 vs 200 ms.\n"
                     "Chart (Engine step, baseline vs. optimized, TP8 with 3 draft tokens): "
                     "Engine step time, baseline vs. optimized: batch 1 at 12K context 6.61 vs 4.21 ms (1.57×); "
                     "batch 1 at 20K context 6.85 vs 4.35 ms (1.57×); batch 4 at 12K context 10.79 vs 6.38 ms (1.69×)."},
            {"source_url": URL + "#kernels",
             "text": "Chart (Time per layer of the large-batch kernels, baseline vs. optimized (µs, lower is better)): "
                     "Time per layer, baseline vs. optimized: routing at EP4 199.6 vs 109.3 µs (1.83×); "
                     "routing at EP8 167.4 vs 60.4 µs (2.77×); attention kernel 162.3 vs 42.7 µs (3.80×)."},
        ]
        rows = chart_labels.comparisons(article)
        technical_evidence.validate({"source_url": URL, "metrics": rows})
        self.assertEqual([r["value"] for r in rows], [4.21, 4.35, 109.3, 60.4, 42.7])
        self.assertEqual([r["baseline_value"] for r in rows], [6.61, 6.85, 199.6, 167.4, 162.3])
        self.assertEqual([r["unit"] for r in rows], ["ms", "ms", "µs", "µs", "µs"])
        self.assertIn("TP8 with 3 draft tokens", rows[0]["conditions"])
        self.assertIn("12K context", rows[0]["conditions"])
        self.assertIn("EP8", rows[3]["conditions"])
        self.assertIn("attention kernel", rows[4]["label"])
        self.assertEqual(rows[-1]["source_url"], URL + "#kernels")

    def test_skips_ambiguous_or_unsafe_comparisons(self):
        valid = ("Chart (GPU step, baseline vs. optimized, 7 draft tokens): "
                 "GPU step latency, baseline vs. optimized: batch 1 at 8K context 8 vs 4 ms (2.00×).")
        for old, new in (("Chart ", "Prose "), ("GPU step latency", "Throughput"),
                         ("baseline vs. optimized", "optimized vs. baseline"), ("8 vs 4", "8 vs"),
                         ("8 vs 4 ms", "8 vs 4"), ("8 vs 4 ms", "8 µs vs 4 ms"),
                         ("4 ms", "0 ms"), ("4 ms", "4 GiB"), ("(2.00×)", "(2.03×)"),
                         ("batch 1 at 8K context ", ""), ("7 draft tokens", "https://example.org"),
                         ("8K context", "<img>"), ("8K context", "上下文")):
            with self.subTest(new=new):
                self.assertEqual(chart_labels.comparisons([{"source_url": URL, "text": valid.replace(old, new)}]), [])

    def test_bad_pair_does_not_discard_valid_neighbor(self):
        line = ("Chart (Latency per request, baseline vs. optimized (ms, lower is better)): "
                "Latency per request, baseline vs. optimized: batch 1 30 vs 20 µs (1.5×); "
                "batch 4 33 ms vs 22 ms (1.5×); batch 8 33 vs 22 ms (2.0×).")
        rows = chart_labels.comparisons([{"source_url": URL, "text": line + "\n" + line}])
        self.assertEqual(len(rows), 1)
        self.assertIn("batch 4", rows[0]["conditions"])

    def test_figure_keeps_percentiles_and_estimate_warnings_without_guessing_missing_axes(self):
        text = ("Figure 1. Throughput as a function of P95 latency at fixed batch size.\n"
                "Chart (Step time by load (12K context)): Some layouts were estimated.\n"
                "Figure 2. More information at https://example.org\n"
                "Figure 3 shows a different workload.")
        rows = chart_labels.figures([dict(text=text, heading="Decode layouts", source_url=URL + "#decode")])
        self.assertEqual(len(rows), 2)
        self.assertIn("P95 latency", rows[0]["description"])
        self.assertIn("12K context", rows[1]["description"])
        self.assertIn("estimates", rows[1]["description"])
        self.assertEqual(rows[1]["source_url"], URL + "#decode")
