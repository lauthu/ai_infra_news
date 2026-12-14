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

    def test_dates_versions_and_decimal_values_must_match_as_written(self):
        old = record("2026-12-11", "old", "Kimi K3 with 1 worker", "32 cores, 6 threads")
        new = record("2026-12-12", "new", "Kimi K3.1", "GPU")
        old["metrics"][0]["value"] = 132.6
        for terms in ("2026-12-12", "Kimi K3.1", "32.6"):
            with self.subTest(terms=terms):
                self.assertEqual([r["id"] for r in search([old, new], terms, 5)], ["new"])

    def test_paper_and_source_identifiers_only_match_the_current_appearance(self):
        items = []
        for version in (1, 2):
            item = record(f"2026-12-1{version}", "abcdef123", "Cache management", "GPU")
            item["original_url"] = f"https://arxiv.org/abs/2612.16993v{version}"
            items.append(item)
        for item in items:
            item["appearances"] = [{"original_url": r["original_url"]} for r in items]
        for term in ("abcdef123", "2612.16993"):
            hit, = search(items, term, 5)
            self.assertEqual(hit["edition"], "2026-12-12")
            self.assertFalse(hit["reviewed"])
            self.assertEqual(len(search(items, term, 5, history=True)), 2)
        self.assertEqual(search(items, "2612.16993v1", 5), [])
        hit, = search(items, "2612.16993v1", 5, history=True)
        self.assertFalse(hit["current"])
        self.assertEqual(get(items, hit["id"], hit["edition"]), items[0])

    def test_delayed_correction_cannot_roll_back_reviewed_revision(self):
        earlier = record("2026-12-14", "a", "Backfill", "Earlier hardware")
        earlier.update(original_url="https://arxiv.org/html/2612.16993v2#S2",
                       review={"summary": "Older revision", "reviewed_on": "2026-12-20"})
        current = record("2026-12-12", "a", "Newer paper", "H100")
        current.update(original_url="https://arxiv.org/abs/2612.16993v10", editorial_review=True)
        for items in ([current, earlier], [earlier, current]):
            self.assertEqual(get(items, "a")["edition"], current["edition"])
            self.assertEqual(search(items, "backfill", 1), [])
            self.assertEqual(search(items, "H100", 1)[0]["edition"], current["edition"])

    def test_query_matches_reference_table_cells(self):
        article = record("2026-12-11", "a", "Compiler", "")
        article["result_tables"] = [{"label": "Table 5", "columns": ["Method", "Score"],
                                     "rows": [["SnapKV", "49.19"], ["Scissorhands", "49.35"]]}]
        self.assertEqual(search([article], "Scissorhands 49.35", 2)[0]["id"], "a")

    def test_retrieve_exact_or_latest_edition(self):
        old = record("2026-12-11-first", "a", "First", "")
        day = record("2026-12-11", "a", "Regular", "")
        updated = record("2026-12-12", "a", "New", "")
        self.assertEqual(get([old, day], "a", None), dict(day, reviewed=False))
        self.assertEqual(get([updated, old, day], "a", None), dict(updated, reviewed=False))
        self.assertEqual(get([old, day], "a", old["edition"]), old)
        with self.assertRaises(ValueError):
            get([day], "a", "2026-12-10")
