# Brand mapping

Each child row in the sales report includes its `parentAsin`. The mapping table holds one row per parent:

| parent_asin | brand |
|---|---|
| PARENT-A1 | Brand A |
| PARENT-B1 | Brand B |

## Why parents and not children
- Fewer rows to maintain
- New sizes and colours are covered automatically
- One place to fix a mistake

The risk is the other side of the same rule: one wrong parent moves all its children.

## Rules in the code
- The same parent under two brands stops the run with an error
- A parent missing from the table goes to `UNMAPPED` and fails validation

## Campaigns
Ads rows have no parent ASIN. This reference version reads the brand from the start of the campaign name (`BRA | Exact | Core` is Brand A), using `samples/campaign_map.csv`. It depends on a consistent naming rule.

## When a brand does not match
1. Run `validate_totals.py` and find the brands marked CHECK.
2. If one brand is high and another is low by a similar amount, look for a wrong parent.
3. Fix the mapping row, then run the same week again.
