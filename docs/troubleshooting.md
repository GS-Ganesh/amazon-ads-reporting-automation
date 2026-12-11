# Troubleshooting

| What you see | Likely cause | Fix |
|---|---|---|
| `AccessDenied: Request has expired` when downloading the ads report | The emailed link is a pre-signed URL that expired (48 hours in this setup) | Send the report again for a fresh link, and run the scenario soon after the email arrives |
| The same week is reported every time | Dates are hardcoded in the request body | Use the date formulas in `make-scenarios/` |
| One brand is high and another is low | A parent ASIN is mapped to the wrong brand | Fix the mapping row and run the week again |
| `UNMAPPED` appears | A new parent ASIN or campaign prefix | Add it to the mapping table |
| Small differences on the first or last day | Time zone difference between Seller Central and the API request | Accept it inside the tolerance |
| Ad spend differs slightly from the Ads console | The two sources add up spend differently, and recent days are still updating | Compare the same date range again a few days later |
| The month does not equal the sum of its weeks | Weeks cross month ends | Request the month separately |
