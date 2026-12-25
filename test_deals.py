from copy import deepcopy
import json
from pathlib import Path
import unittest

from deals import audit, period


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("example.json").read_text(encoding="utf-8"))
        self.first = self.data["candidates"][0]
        self.source = self.first["sources"][0]

    def outcome(self):
        return audit(self.data, "expanded")["rows"][0]["confidence"]

    def test_core_and_expanded_are_separate(self):
        strict = audit(self.data, "core")
        broad = audit(self.data, "expanded")
        self.assertEqual(strict["confirmed_by_kind"], {"investment": 1})
        self.assertEqual(broad["confirmed_by_kind"], {"investment": 1, "team_move": 1})
        self.assertEqual(broad["counts"], {"confirmed": 2, "unconfirmed": 1, "held": 1, "excluded": 1})
        self.assertNotIn("unconfirmed", strict["counts"])
        self.assertEqual(strict["rows"][0], broad["rows"][0])

    def test_access_is_necessary_but_insufficient(self):
        for key in ("direct", "accessible", "names_parties"):
            self.source[key] = False
            self.assertEqual(self.outcome(), "held")
            self.source[key] = True
        self.source["publisher"] = "other"
        self.assertEqual(self.outcome(), "held")

    def test_news_never_proves_a_deal(self):
        self.source["publisher"] = "news"
        self.first["sources"].append({**self.source, "ref": "another-report"})
        self.assertEqual(self.outcome(), "unconfirmed")
        self.source["publisher"] = "participating_investor"
        self.assertEqual(self.outcome(), "confirmed")

    def test_statement_must_match_kind_and_stage(self):
        self.first["kind"] = "acquisition"
        self.assertEqual(self.outcome(), "held")
        self.source["kind"] = "acquisition"
        self.first["stage"] = "closed"
        self.source["stage"] = "agreed"
        self.assertEqual(self.outcome(), "held")
        self.first["kind"] = "unclear"
        self.assertEqual(self.outcome(), "held")

    def test_month_precision_and_publication_cutoff(self):
        self.assertEqual(period("2032-02")[1].day, 29)
        self.first["date"] = "2032-02"
        self.data["start"] = "2032-02-02"
        self.assertEqual(self.outcome(), "held")
        self.first["date"] = "2031-12"
        self.assertEqual(self.outcome(), "excluded")
        self.first["date"] = None
        self.assertEqual(self.outcome(), "held")
        self.first["date"] = "2032-03-12"
        for publication in ["2033-01-01", None]:
            self.source["published"] = publication
            self.assertEqual(self.outcome(), "held")

    def test_duplicate_sources_and_candidate_rows_fail(self):
        self.first["sources"].append(deepcopy(self.source))
        with self.assertRaisesRegex(ValueError, "repeated"):
            self.outcome()
        self.first["sources"].pop()
        self.data["candidates"].append({**self.first, "id": "different"})
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.outcome()

    def test_malformed_fields_fail(self):
        for bad in ["2032-02-30", "2032-4", "2032", ""]:
            with self.assertRaises(ValueError):
                period(bad)
        for key, value in [("hypotheses", []), ("business_model", " "), ("is_ai_startup", 1)]:
            data = deepcopy(self.data)
            data["candidates"][0][key] = value
            with self.assertRaises(ValueError):
                audit(data, "core")
        self.source["accessible"] = "yes"
        with self.assertRaises(ValueError):
            self.outcome()
