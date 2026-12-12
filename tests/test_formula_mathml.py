import unittest
from xml.etree import ElementTree as ET

from scripts import formula_mathml, technical_evidence


class FormulaTests(unittest.TestCase):
    def test_native_fraction_scripts_and_limits(self):
        expr = r"G_{t}^{\mathrm{reuse}}=\frac{1}{T_D}\sum_{u}p_u"
        parsed = ET.fromstring(formula_mathml.mathml(expr))
        self.assertEqual(parsed.tag, "{" + formula_mathml.MATHML + "}math")
        self.assertEqual(parsed.attrib["display"], "block")
        for element in ("mfrac", "msubsup", "munder"):
            self.assertIsNotNone(parsed.find(".//{*}" + element))

    def test_curated_typesetting_keeps_original_source_notation(self):
        url = "https://arxiv.org/abs/2612.12345v1"
        f = {"label": "Budget", "context": "Both times are in seconds.", "source_url": url,
             "expression": "B* = Bytes(N) / C*", "latex": r"B^{*}=\frac{\operatorname{Bytes}(N)}{C^{*}}"}
        evidence = {"source_url": url, "formulas": [f]}
        self.assertEqual(technical_evidence.validate(evidence), evidence)
        markup = formula_mathml.formula_html(f)
        self.assertIn("<mfrac>", markup)
        self.assertIn("<code>B* = Bytes(N) / C*</code>", markup)

    def test_invalid_and_nonmath_input_falls_back_to_escaped_notation(self):
        for expression in (r"\frac{1", r"\notACommand{a}", r"\href{https://example.org}{x}", "<img src=x>"):
            with self.subTest(expression=expression):
                html = formula_mathml.formula_html({"expression": expression})
                self.assertNotIn("<img", html)
                self.assertNotIn("href=", html)
                if expression.startswith("\\"):
                    self.assertNotIn("<math", html)
                    self.assertIn("typesetting unavailable", html)
                    self.assertIn("<pre><code>", html)
