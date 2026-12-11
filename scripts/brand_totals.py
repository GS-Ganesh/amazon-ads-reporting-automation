"""Brand totals from a sales report and an ads report. Standard library only."""
import csv
from collections import defaultdict
from datetime import date, timedelta

UNMAPPED = "UNMAPPED"


def last_full_week(today: date) -> tuple:
    """The most recent complete Monday to Sunday before today."""
    sunday = today - timedelta(days=today.isoweekday())
    return sunday - timedelta(days=6), sunday


def read_csv(path) -> list:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def money(value) -> float:
    """Read '$1,234.50', '1234.5' or an empty cell."""
    text = str(value or "").replace("$", "").replace(",", "").strip()
    return float(text) if text else 0.0


def load_map(rows: list, key: str) -> dict:
    """Build key -> brand. The same key with two brands is an error, not a guess."""
    mapping = {}
    for row in rows:
        k, brand = row[key].strip(), row["brand"].strip()
        if mapping.get(k, brand) != brand:
            raise ValueError(f"{k} is mapped to both {mapping[k]} and {brand}")
        mapping[k] = brand
    return mapping


def campaign_brand(name: str, prefixes: dict) -> str:
    """Match a campaign by its name prefix. The longest prefix wins."""
    for prefix in sorted(prefixes, key=len, reverse=True):
        if name.upper().startswith(prefix.upper()):
            return prefixes[prefix]
    return UNMAPPED


def brand_totals(report: dict, ads: list, parent_map: dict, prefixes: dict) -> dict:
    """Return brand -> metrics. Anything unmapped is kept under UNMAPPED, never dropped.

    report: GET_SALES_AND_TRAFFIC_REPORT JSON with asinGranularity CHILD.
    Each child row carries its parentAsin, and the brand comes from the parent.
    """
    out = defaultdict(lambda: {"sales": 0.0, "units": 0, "order_items": 0, "ad_spend": 0.0, "ad_sales": 0.0})
    for row in report["salesAndTrafficByAsin"]:
        sales, t = row["salesByAsin"], out[parent_map.get(row["parentAsin"], UNMAPPED)]
        t["sales"] += float(sales["orderedProductSales"]["amount"])
        t["units"] += int(sales["unitsOrdered"])
        t["order_items"] += int(sales["totalOrderItems"])
    for row in ads:
        t = out[campaign_brand(row["campaign"], prefixes)]
        t["ad_spend"] += money(row["spend"])
        t["ad_sales"] += money(row["ad_sales"])
    return {brand: with_ratios(t) for brand, t in sorted(out.items())}


def with_ratios(t: dict) -> dict:
    def ratio(a, b):
        return round(a / b, 4) if b else None

    t = {k: round(v, 2) for k, v in t.items()}
    return {**t, "roas": ratio(t["ad_sales"], t["ad_spend"]), "acos": ratio(t["ad_spend"], t["ad_sales"]),
            "tacos": ratio(t["ad_spend"], t["sales"])}
