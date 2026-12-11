import unittest

from scripts.query import get, search


def record(edition, source_id, title, conditions):
    return {"edition": edition, "date": edition[:10], "id": source_id, "title": title,
            "permalink": f"{edition}/#item-{source_id}", "tags": ["prefix caching"],
            "summary": "A measured result", "metrics": [{"conditions": conditions, "value": 32.6}]}


class QueryTests(unittest.TestCase):
    def test_terms_span_tags_and_metric_conditions(self):
        one = record("2026-12-11", "a", "Cache management", "OpenSWE, PCIe 5.0")
        two = record("2026-12-12", "b", "Cache management", "NVLink")
        self.assertEqual([r["id"] for r in search([one, two], "cache PCIe", 5)], ["a"])
        self.assertEqual(search([one], "NVLink", 5), [])
        self.assertEqual(search([one], "32.6", 5)[0]["id"], "a")

    def test_query_matches_reference_table_cells(self):
        article = record("2026-12-11", "a", "Compiler", "")
        article["result_tables"] = [{"label": "Table 5", "columns": ["Method", "Score"],
                                     "rows": [["SnapKV", "49.19"], ["Scissorhands", "49.35"]]}]
        self.assertEqual(search([article], "Scissorhands 49.35", 2)[0]["id"], "a")

    def test_retrieve_exact_or_latest_edition(self):
        old = record("2026-12-11-first", "a", "First", "")
        day = record("2026-12-11", "a", "Regular", "")
        updated = record("2026-12-12", "a", "New", "")
        self.assertEqual(get([old, day], "a", None), day)
        self.assertEqual(get([updated, old, day], "a", None), updated)
        self.assertEqual(get([old, day], "a", old["edition"]), old)
        with self.assertRaises(ValueError):
            get([day], "a", "2026-12-10")
