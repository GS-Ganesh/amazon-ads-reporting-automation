# Make.com scenarios

These are build instructions, not exported blueprints. Every ID is a placeholder.

## Scenario 1: sales

1. **Schedule:** every Monday
2. **SP-API call:** `POST /reports/2021-06-30/reports` with [sales-report-request.json](sales-report-request.json)
3. **Wait and check:** `GET /reports/2021-06-30/reports/{reportId}` until `processingStatus` is `DONE`. Stop on `FATAL` or `CANCELLED`.
4. **Get the file:** `GET /reports/2021-06-30/documents/{reportDocumentId}`, download the URL, and decompress it if it is GZIP
5. **Iterator:** `salesAndTrafficByAsin`
6. **Search rows:** find the brand by `parentAsin` in the mapping sheet
7. **Router:** one route per brand, plus a fallback route for unmapped rows
8. **Add a row:** to the `Automation Input` tab of that brand's sheet

For the monthly figures, use a copy with the month's dates and `period_type` set to `MONTH`.

### Dates
The request uses `addDays(now; -7)` and `addDays(now; -1)`. Run on a Monday, that is the previous Monday to Sunday. On any other day it gives the wrong week, so check the dates when you run it by hand. `last_full_week()` in `scripts/brand_totals.py` works on any day.

## Scenario 2: ads

1. **Gmail, watch emails:** filter by the report sender and subject
2. **Text parser:** extract the download link
3. **HTTP GET:** download the file soon, because the link expires
4. **CSV parser**
5. **Router:** by campaign name prefix, with a fallback route
6. **Add a row:** to `Automation Input` with `source` set to `ADS`

## Before sharing an exported blueprint
Remove connection IDs, sheet IDs, email addresses, webhook URLs, account IDs and real brand names.
