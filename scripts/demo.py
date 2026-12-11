"""Run the whole flow on fictional data:  python scripts/demo.py"""
import json
from datetime import date
from pathlib import Path

from brand_totals import brand_totals, last_full_week, load_map, read_csv
from validate_totals import compare, load_expected, show

S = Path(__file__).resolve().parents[1] / "samples"


def pct(value):
    return "-" if value is None else f"{value:.1%}"


def main():
    start, end = last_full_week(date(2030, 1, 16))
    report = json.loads((S / "sales_report.json").read_text())
    ads, prefixes = read_csv(S / "ads_report.csv"), load_map(read_csv(S / "campaign_map.csv"), "prefix")
    expected = load_expected(S / "seller_central_totals.csv")

    print(f"1. Weekly report, {start} to {end}\n")
    print(f"{'Brand':<10} {'Sales':>10} {'Units':>6} {'Ad spend':>9} {'ROAS':>5} {'ACOS':>6} {'TACOS':>6}")
    good = brand_totals(report, ads, load_map(read_csv(S / "brand_map.csv"), "parent_asin"), prefixes)
    for brand, t in good.items():
        roas = "-" if t["roas"] is None else f"{t['roas']:.2f}"
        print(f"{brand:<10} {t['sales']:>10,.2f} {t['units']:>6} {t['ad_spend']:>9,.2f} {roas:>5} "
              f"{pct(t['acos']):>6} {pct(t['tacos']):>6}")

    print("\n2. Check against Seller Central\n")
    show(compare(good, expected))

    print("\n3. Same data with ONE parent ASIN mapped to the wrong brand\n")
    bad = brand_totals(report, ads, load_map(read_csv(S / "brand_map_wrong.csv"), "parent_asin"), prefixes)
    show(compare(bad, expected))
    print("\nEvery child under that parent moved with it. The per-brand check is what catches this.")


if __name__ == "__main__":
    main()
