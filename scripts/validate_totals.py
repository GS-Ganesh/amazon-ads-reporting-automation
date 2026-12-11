"""Compare automated brand totals with a Seller Central export.

python scripts/validate_totals.py --report samples/sales_report.json --map samples/brand_map.csv \
    --expected samples/seller_central_totals.csv

Exit code is 1 when any brand is outside the tolerance, so a scheduler can alert on it.
"""
import argparse
import json
import sys

from brand_totals import UNMAPPED, brand_totals, load_map, money, read_csv


def compare(actual: dict, expected: dict, tolerance: float = 0.01) -> list:
    """Return one row per brand seen on either side, for sales and units."""
    rows = []
    for brand in sorted(set(actual) | set(expected)):
        for metric in ("sales", "units"):
            got = actual.get(brand, {}).get(metric, 0)
            want = expected.get(brand, {}).get(metric, 0)
            diff = round(got - want, 2)
            ok = abs(diff) <= abs(want) * tolerance and not (brand == UNMAPPED and got)
            rows.append({"brand": brand, "metric": metric, "automated": got, "seller_central": want,
                         "diff": diff, "ok": ok})
    return rows


def load_expected(path) -> dict:
    return {r["brand"]: {"sales": money(r["sales"]), "units": int(money(r["units"]))} for r in read_csv(path)}


def show(rows: list) -> None:
    print(f"{'Brand':<10} {'Metric':<7} {'Automated':>11} {'Seller Central':>15} {'Diff':>10}  Result")
    for r in rows:
        print(f"{r['brand']:<10} {r['metric']:<7} {r['automated']:>11,.2f} {r['seller_central']:>15,.2f} "
              f"{r['diff']:>+10,.2f}  {'OK' if r['ok'] else 'CHECK'}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Compare brand totals with Seller Central")
    p.add_argument("--report", required=True)
    p.add_argument("--map", required=True)
    p.add_argument("--expected", required=True)
    p.add_argument("--tolerance", type=float, default=0.01, help="allowed difference, 0.01 = 1%%")
    a = p.parse_args(argv)
    with open(a.report, encoding="utf-8") as f:
        report = json.load(f)
    actual = brand_totals(report, [], load_map(read_csv(a.map), "parent_asin"), {})
    rows = compare(actual, load_expected(a.expected), a.tolerance)
    show(rows)
    return 0 if all(r["ok"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
