import unittest

from scripts.result_tables import extract, validate


URL = "https://arxiv.org/html/2612.16196v1"
TABLE = """<figure id="S5.T1" class="ltx_table">
<figcaption>Table 1: Measured throughput.</figcaption><table><tr><th></th><th>tokens/s</th></tr>
<tr><th>Base</th><td>1,200</td></tr><tr><th>New</th><td>1,350</td></tr></table></figure>"""


class ResultTableTests(unittest.TestCase):
    def test_exact_headers_rows_and_anchor(self):
        result = extract(TABLE, URL)
        self.assertEqual(result[0]["columns"], ["Row", "tokens/s"])
        self.assertEqual(result[0]["rows"], [["Base", "1,200"], ["New", "1,350"]])
        self.assertEqual(result[0]["source_url"], URL + "#S5.T1")
        validate(result)

    def test_skip_ambiguous_headers_and_non_numeric_tables(self):
        self.assertEqual(extract(TABLE.replace("<td>", '<td colspan="2">'), URL), [])
        self.assertEqual(extract(TABLE.replace("1,200", "unknown"), URL), [])
        self.assertEqual(extract(TABLE.replace("<th>tokens/s</th>", "<th></th>"), URL), [])
        self.assertEqual(extract(TABLE.replace("</table>", "<table></table></table>"), URL), [])

    def test_literal_math_percent_is_not_repeated(self):
        html = TABLE.replace("1,200", '<math alttext="12\\%"><mn>12</mn><annotation>12%</annotation></math>')
        self.assertEqual(extract(html, URL)[0]["rows"][0][1], "12%")

    def test_formatted_numbers_must_not_turn_into_other_measurements(self):
        for cell in ("10<sup>3</sup>", "11<br>22", "8<sub>2</sub>", '5<img alt="×">2'):
            with self.subTest(cell=cell):
                self.assertEqual(extract(TABLE.replace("1,200", cell), URL), [])
