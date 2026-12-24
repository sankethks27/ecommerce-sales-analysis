SELECT month,
       SUM(CASE WHEN line_class='purchase' THEN line_value_1e4 ELSE 0 END) AS gross_purchase_1e4,
       SUM(CASE WHEN line_class='cancellation' THEN -line_value_1e4 ELSE 0 END) AS cancellation_value_1e4,
       SUM(CASE WHEN line_class='other_adjustment' THEN line_value_1e4 ELSE 0 END) AS other_adjustment_1e4,
       SUM(CASE WHEN line_class<>'excluded_nonpositive_price_or_zero_qty' THEN line_value_1e4 ELSE 0 END) AS signed_value_1e4,
       COUNT(DISTINCT CASE WHEN line_class='purchase' THEN invoice_no END) AS purchase_invoices,
       SUM(CASE WHEN line_class='purchase' THEN quantity ELSE 0 END) AS purchase_quantity
FROM transaction_lines
GROUP BY month
ORDER BY month;
