# E-commerce Sales Analysis — Findings

## Executive summary
The dataset contains 541,909 actual historical online retail invoice lines from 1 December 2010 to 9 December 2011 (UK-based retailer). Of these, 530,104 lines meet the positive purchase definition, spanning 19,960 distinct purchase invoices.

| KPI | Value |
|---|---:|
| Original line records | 541,909 |
| Eligible purchase lines | 530,104 |
| Distinct purchase invoices | 19,960 |
| Identified purchasing customers | 4,338 |
| Recorded purchase countries | 38 |
| Recorded purchase stock codes | 3,922 |
| Gross positive purchase value | £10,666,684.54 |
| Recorded cancellation value (positive magnitude) | £896,812.49 |
| Other eligible signed adjustments | £0.00 |
| Signed eligible transaction value | £9,769,872.05 |
| Average gross purchase invoice | £534.40 |
| Cancellation value / gross purchases | 8.41% |

These are project-defined transaction values, not verified recognized revenue or profit. The reconciliation is exact in 0.0001 GBP units; values above are rounded for display. Cancellation value divided by gross purchases is a ratio of amounts, not a linked-invoice cancellation probability.

## 1. Monthly performance
Among complete observed months, November 2011 has the highest gross purchases: £1,509,496.33 across 2,769 distinct purchase invoices. October 2011 is £1,154,979.30 and September 2011 is £1,058,590.17. December 2011 contributes £638,792.68 through 9 December only; comparing it directly with November would be misleading.

This suggests a period of high observed purchase activity before year-end. A retailer could review staffing, fulfillment and inventory readiness, but the data alone do not identify a causal seasonal effect or demonstrate that another year will follow the same pattern.

[Monthly gross](figures/01_monthly_gross.png) and [gross versus signed](figures/02_gross_vs_signed.png).

## 2. Country concentration
The United Kingdom accounts for £9,025,222.08, about 84.61% of observed gross purchase value. Leading non-UK recorded markets are the Netherlands (£285,446.34), EIRE (£283,453.96), Germany (£228,867.14), and France (£209,715.11). Country labels are taken as recorded.

Market concentration may justify investigating shipping, payment and service performance in major markets. This analysis does not establish demand in the wider population or international expansion profitability.

[International markets](figures/03_international_markets.png).

## 3. Stock-code concentration
The largest eligible stock code is DOT (DOTCOM POSTAGE), £206,248.77. It is an example of a non-merchandise code that cannot be hidden from an all-transaction metric. Among other top codes:
- 22423 (REGENCY CAKESTAND 3 TIER): £174,484.74, 1,988 purchase invoices.
- 23843 (PAPER CRAFT , LITTLE BIRDIE): £168,469.60, one purchase invoice with 80,995 units.
- 85123A (WHITE HANGING HEART T-LIGHT HOLDER): £104,518.80, 2,198 purchase invoices.

Large individual orders can dominate a stock-code total. Review the associated original lines and reconcile reversals before making stocking decisions; use a curated merchandise catalog for product margin analysis. The table preserves source codes and representative descriptions.

[Stock codes](figures/04_stock_code_sales.png).

## 4. Observed repeat purchase activity
Among 4,338 identified purchasing customers, 2,845 placed two or more distinct eligible purchase invoices (65.58%), while 1,493 had one. Unidentified customer purchases account for £1,755,276.64 of gross value and cannot be assigned to customers.

This is an observed-period repeat-purchase metric, not a lifetime retention rate. The window may omit earlier and later purchases, and wholesalers may behave differently from individual consumers. Avoid inventing customer IDs.

[Customer activity](figures/05_repeat_customers.png).

## 5. Weekdays and order sizes
Thursday has the largest observed number of distinct purchase invoices (4,246) among the recorded weekdays; Saturday has no eligible purchase invoices in the archive. Total weekday counts depend on operating days and date coverage, and should not be treated as per-day traffic without an appropriate calendar denominator.

11,390 purchase invoices are in the £200 to below £1,000 band; 1,842 are £1,000 or higher, contributing £5,123,605.07 of gross value. Investigate bulk-order dependence and fulfillment capacity instead of assuming every order is comparable.

[Weekday invoices](figures/06_weekday_invoices.png) and [invoice value bands](figures/08_invoice_bands.png).

## 6. Cancellations and quality
- 9,288 eligible recorded cancellation lines total £896,812.49.
- 2,517 nonpositive-price lines are excluded from monetary KPIs, but retained in the CSV/database; their raw signed value is -£22,124.12.
- 135,080 original customer-ID values and 1,454 original descriptions are blank.
- 5,268 original rows are exact duplicates after the first occurrence. There is no independent unique line-item key, so the primary analysis retains them. Removing flagged duplicate purchase lines hypothetically lowers gross value to £10,642,110.80 (difference £24,573.74). Deduplication is a sensitivity test, not a validated correction.

[Cancellation value by month](figures/07_cancellations.png).

## 7. Technical validation
The original UCI archive is checksum-pinned. The SQLite database stores all line records with unique local row IDs. All gross amounts are summed in scaled integers. Independent Pandas KPI/group computations reconcile with SQL, including country, month, stock code, purchase invoice values, and signed value identity.

## Recommendations
1. Build a validated sales and cancellations dashboard using stable invoice/line identifiers.
2. Review high-value stock-code outliers and cancellation records with business owners.
3. Improve customer-ID capture only when appropriate under data protection requirements.
4. Confirm complete comparable periods and use additional years before forecasting seasonality.
5. Obtain cost, margin, payment and tax data for profitability and accounting analysis; none is available here.

Source: Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33. CC BY 4.0. Historical observational data from one retailer; not representative of current e-commerce.
