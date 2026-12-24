-- One row: source and signed transaction KPIs (not audited recognized revenue).
SELECT COUNT(*) AS source_lines,
       SUM(CASE WHEN line_class='purchase' THEN 1 ELSE 0 END) AS purchase_lines,
       COUNT(DISTINCT CASE WHEN line_class='purchase' THEN invoice_no END) AS purchase_invoices,
       COUNT(DISTINCT CASE WHEN line_class='purchase' THEN customer_id END) AS identified_customers,
       COUNT(DISTINCT CASE WHEN line_class='purchase' THEN country END) AS purchase_countries,
       COUNT(DISTINCT CASE WHEN line_class='purchase' THEN stock_code END) AS purchase_stock_codes,
       SUM(CASE WHEN line_class='purchase' THEN line_value_1e4 ELSE 0 END) AS gross_purchase_1e4,
       SUM(CASE WHEN line_class='cancellation' THEN -line_value_1e4 ELSE 0 END) AS cancellation_value_1e4,
       SUM(CASE WHEN line_class='other_adjustment' THEN line_value_1e4 ELSE 0 END) AS other_adjustment_1e4,
       SUM(CASE WHEN line_class<>'excluded_nonpositive_price_or_zero_qty' THEN line_value_1e4 ELSE 0 END) AS signed_value_1e4,
       SUM(CASE WHEN line_class='purchase' AND customer_id IS NULL THEN line_value_1e4 ELSE 0 END) AS unknown_customer_purchase_1e4,
       SUM(CASE WHEN line_class='purchase' AND exact_duplicate_after_first=0 THEN line_value_1e4 ELSE 0 END) AS gross_without_duplicate_1e4,
       SUM(CASE WHEN line_class='excluded_nonpositive_price_or_zero_qty' THEN 1 ELSE 0 END) AS excluded_lines
FROM transaction_lines;
