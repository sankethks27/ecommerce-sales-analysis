# Data dictionary

## Original columns (unchanged workbook in archive)
| Field | Meaning |
|---|---|
| InvoiceNo | Invoice identifier (C prefix identifies cancellation) |
| StockCode | Original product or transaction code |
| Description | Recorded item description; can be missing |
| Quantity | Signed quantity |
| InvoiceDate | Recorded transaction date/time |
| UnitPrice | Recorded unit price in sterling (GBP) |
| CustomerID | Pseudonymous customer identifier; can be missing |
| Country | Recorded customer country label |

## Normalized CSV and SQLite fact table
| Field | Type | Meaning |
|---|---|---|
| line_id | integer | Local 1-based original row index; primary key |
| invoice_no | text | Preserve invoice text codes; read as string |
| stock_code | text | Preserve stock codes; read as string |
| description | nullable text | Source description |
| quantity | integer | Signed quantity |
| invoice_date | text | YYYY-MM-DD HH:MM:SS |
| unit_price_1e4 | integer | Unit price × 10,000; divide by 10,000 for GBP |
| customer_id | nullable text | Preserve anonymized ID; do not impute |
| country | text | Source country |
| exact_duplicate_after_first | integer flag | Equal to an earlier source row across all 8 original fields |
| month | text | Derived YYYY-MM, computed in view / CSV |
| line_value_1e4 | integer | Quantity × scaled unit price, computed in view / CSV |
| line_class | text | purchase, cancellation, other_adjustment, excluded_nonpositive_price_or_zero_qty |

## Report definitions
See README for purchase/cancellation rules and metric denominators. Monetary names ending in _1e4 are integer units of 0.0001 GBP; corresponding _gbp columns have conversion by 10,000. 
- kpis.csv: all-source counts, purchase lines/invoices/customers/countries/codes, gross, cancellation, other adjustment, signed eligible value, unknown-customer value, gross excluding flagged duplicates, excluded count.
- monthly_sales.csv: monthly gross, cancellation, other adjustment, signed value, purchase invoices and quantity; partial_month indicates incomplete December 2011.
- country_sales.csv: purchase aggregates by recorded country.
- product_sales.csv: purchase aggregates by exact source stock code and most frequent observed description; description variants are counted (nullable descriptions not counted).
- customer_activity.csv: one vs two-plus observed purchase invoices per known customer (aggregate only).
- weekday_sales.csv: gross, purchase invoice count and quantity by recorded weekday (SQLite %w Sunday=0).
- line_quality.csv: classification counts, raw signed value and null/duplicate indicators; raw signed value includes excluded entries for auditing.
- invoice_value_bands.csv: bins of gross per distinct purchase invoice, using cut points £50/£200/£1000.

Privacy: do not identify anyone from the anonymized source customer identifiers or publish customer-level profiles.
