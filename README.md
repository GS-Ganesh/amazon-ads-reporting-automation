# Amazon Ads Reporting Automation

[![tests](https://github.com/GS-Ganesh/amazon-ads-reporting-automation/actions/workflows/tests.yml/badge.svg)](https://github.com/GS-Ganesh/amazon-ads-reporting-automation/actions/workflows/tests.yml)

Automated weekly and monthly PPC and sales reporting for multi-brand Amazon sellers, built with SP-API, Make.com and Google Apps Script.

> **What is in this repo:** a sanitized reference version of a client automation. The code was written for this repo and runs on fictional data. The Make.com scenarios are described step by step; the client's own scenarios, sheets and figures are not included.

## The problem

- One seller, several brands, several Amazon accounts.
- Weekly and monthly reports were copied by hand from Seller Central and the Ads console, which caused errors and delays.
- Sales were credited to the wrong brand, because child ASINs only connect to a brand through their parent ASIN.

## What it does

- Pulls the weekly sales report from SP-API
- Finds each product's brand through a parent ASIN mapping table
- Reads the scheduled Amazon Ads report that arrives by email
- Sends each brand's rows to its own Google Sheet
- Fills the weekly and monthly tabs: sales, units, order items, ad spend, ad sales, ROAS, ACOS, TACOS
- Checks the totals against Seller Central, brand by brand

## Architecture

```mermaid
flowchart TD
    A[SP-API sales and traffic report] --> M[Make.com]
    E[Amazon Ads report email] --> G[Gmail watch and link parser]
    G --> C[Download and parse CSV]
    C --> M
    T[(Parent ASIN to brand table)] --> M
    M --> R{Router}
    R --> S1[Brand A sheet]
    R --> S2[Brand B sheet]
    R --> S3[Brand C sheet]
    S1 & S2 & S3 --> P[Apps Script fills weekly and monthly tabs]
    P --> V[Python check against Seller Central]
```

More detail: [architecture](docs/architecture.md) | [brand mapping](docs/asin-brand-mapping.md) | [troubleshooting](docs/troubleshooting.md) | [Make.com scenarios](make-scenarios/README.md)

## Try it

Python 3.9 or newer. No installs, keys or network access.

```bash
python scripts/demo.py
```

The demo builds the weekly report, checks it, then repeats the check with one parent ASIN mapped to the wrong brand:

```
Brand      Metric    Automated  Seller Central       Diff  Result
Brand A    sales      6,176.50        2,870.50  +3,306.00  CHECK
Brand B    sales        420.00        3,741.10  -3,321.10  CHECK
Brand C    sales        300.00          300.00      +0.00  OK
```

The grand total still looks right, so only a per-brand check finds this mistake.

## Setup for a live account

1. **SP-API:** register an app, authorise the seller account, and store the credentials in your Make.com connection.
2. **Mapping table:** one row per parent ASIN with its brand. See `samples/brand_map.csv`.
3. **Make.com:** build the two scenarios in [make-scenarios](make-scenarios/README.md).
4. **Google Sheets:** in each brand's sheet, add an `Automation Input` tab and paste in `apps-script/updateBrandReports.gs`.
5. **Schedule:** run Make.com on Monday, then a time trigger for `updateBrandReports`.

## Validation

```bash
python scripts/validate_totals.py --report samples/sales_report.json \
  --map samples/brand_map.csv --expected samples/seller_central_totals.csv
```

The default tolerance is 1%. The command exits with code 1 when a brand is outside it or when any sales are unmapped.

## Tests

```bash
python -m unittest discover -s tests -b
node tests/test_apps_script.js
```

## Lessons learned

- **Map on the parent ASIN.** One wrong parent row moves every child under it to the wrong brand.
- **Never drop unmapped products.** They show as `UNMAPPED`, so a new product is noticed in its first week.
- **Expect small differences.** Seller Central days and API timestamps can use different time zones, so edge days may not match exactly.
- **Ads report links expire.** The emailed link is temporary, so the scenario has to run soon after the email arrives.
- **Do not hardcode dates.** A fixed date range makes the automation a one-time run.

## Roadmap

- Coupon and promotion reporting
- Best Sellers Rank tracking
- Monthly budget tracking
- Alerts when a difference goes over the tolerance
