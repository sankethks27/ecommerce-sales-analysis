-- One invoice can have multiple line items. Aggregate before grouping invoices.
WITH totals AS (
 SELECT invoice_no, SUM(line_value_1e4) AS gross_1e4 FROM transaction_lines
 WHERE line_class='purchase' GROUP BY invoice_no
), bands AS (
 SELECT gross_1e4, CASE WHEN gross_1e4<500000 THEN 'Under £50'
 WHEN gross_1e4<2000000 THEN '£50 to <£200'
 WHEN gross_1e4<10000000 THEN '£200 to <£1,000'
 ELSE '£1,000+' END AS invoice_band
 FROM totals
)
SELECT invoice_band,COUNT(*) AS purchase_invoices,SUM(gross_1e4) AS gross_purchase_1e4
FROM bands GROUP BY invoice_band ORDER BY MIN(gross_1e4);
