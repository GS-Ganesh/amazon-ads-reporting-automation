# Architecture

| Step | Tool | What happens |
|---|---|---|
| 1. Sales data | Make.com + SP-API | Requests `GET_SALES_AND_TRAFFIC_REPORT` with `dateGranularity: DAY` and `asinGranularity: CHILD` |
| 2. Brand mapping | Google Sheets | Looks up the brand by parent ASIN; children inherit it |
| 3. Ads data | Gmail + Make.com | Finds the report email, extracts the link, downloads and parses the CSV |
| 4. Routing | Make.com router | One route per brand, plus a fallback route for unmapped rows |
| 5. Reports | Apps Script | Adds up the rows and fills the weekly and monthly tabs |
| 6. Validation | Python | Compares brand totals with Seller Central |

## The ASIN section is one total for the whole range

The report has two parts. `salesAndTrafficByDate` is split by day. `salesAndTrafficByAsin` is a single total per ASIN for the full date range, even with `dateGranularity: DAY`.

So weekly and monthly figures need **separate requests**. Weeks cross month ends, which means adding up weekly reports does not give a correct month.

## Running it twice is safe

Make.com may retry, and people re-run reports. Each input row is identified by period, source and item, and a later row replaces an earlier one. Each period has one row in the report tab.

## `Automation Input` columns

`period_type` (WEEK or MONTH), `period_start`, `source` (SALES or ADS), `item_id`, `sales`, `units`, `order_items`, `ad_spend`, `ad_sales`
