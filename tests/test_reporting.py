import json
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from brand_totals import (UNMAPPED, brand_totals, campaign_brand, last_full_week,  # noqa: E402
                          load_map, money, read_csv)
from validate_totals import compare, main  # noqa: E402

S = ROOT / "samples"


def child(parent, sales, units=1):
    return {"parentAsin": parent, "childAsin": "C", "salesByAsin": {
        "orderedProductSales": {"amount": sales}, "unitsOrdered": units, "totalOrderItems": units}}


class ReportingTests(unittest.TestCase):
    def test_week_is_always_the_last_complete_monday_to_sunday(self):
        for n in range(400):
            today = date(2030, 1, 1) + timedelta(days=n)
            start, end = last_full_week(today)
            self.assertEqual((start.isoweekday(), end.isoweekday(), (end - start).days), (1, 7, 6))
            self.assertTrue(1 <= (today - end).days <= 7)

    def test_children_inherit_the_brand_of_their_parent(self):
        t = brand_totals({"salesAndTrafficByAsin": [child("P", 10), child("P", 5)]}, [], {"P": "Brand A"}, {})
        self.assertEqual(t["Brand A"]["sales"], 15)

    def test_unmapped_sales_are_shown_and_fail_the_check(self):
        t = brand_totals({"salesAndTrafficByAsin": [child("NEW", 10)]}, [], {}, {})
        self.assertEqual(t[UNMAPPED]["sales"], 10)
        self.assertFalse(all(r["ok"] for r in compare(t, t)))

    def test_one_parent_with_two_brands_is_an_error(self):
        with self.assertRaises(ValueError):
            load_map([{"parent_asin": "P", "brand": "A"}, {"parent_asin": "P", "brand": "B"}], "parent_asin")

    def test_longest_campaign_prefix_wins(self):
        prefixes = {"BR": "Brand A", "BRB": "Brand B"}
        self.assertEqual(campaign_brand("brb | auto", prefixes), "Brand B")
        self.assertEqual(campaign_brand("other", prefixes), UNMAPPED)

    def test_money_formats(self):
        self.assertEqual([money("$1,234.50"), money("7"), money(""), money(None)], [1234.5, 7.0, 0.0, 0.0])

    def test_ratios_are_empty_when_there_is_nothing_to_divide_by(self):
        t = brand_totals({"salesAndTrafficByAsin": [child("P", 10)]}, [], {"P": "A"}, {})["A"]
        self.assertEqual((t["roas"], t["acos"]), (None, None))

    def test_brand_missing_from_automation_fails_the_check(self):
        self.assertFalse(all(r["ok"] for r in compare({}, {"A": {"sales": 100.0, "units": 2}})))

    def test_wrong_mapping_moves_sales_but_keeps_the_grand_total(self):
        report = json.loads((S / "sales_report.json").read_text())
        good, bad = (brand_totals(report, [], load_map(read_csv(S / f), "parent_asin"), {})
                     for f in ("brand_map.csv", "brand_map_wrong.csv"))
        self.assertNotEqual(good["Brand A"]["sales"], bad["Brand A"]["sales"])
        self.assertAlmostEqual(sum(t["sales"] for t in good.values()), sum(t["sales"] for t in bad.values()))

    def test_command_exit_codes(self):
        def run(name):
            return main(["--report", str(S / "sales_report.json"), "--map", str(S / name),
                         "--expected", str(S / "seller_central_totals.csv")])
        self.assertEqual((run("brand_map.csv"), run("brand_map_wrong.csv")), (0, 1))


if __name__ == "__main__":
    unittest.main(buffer=True)
