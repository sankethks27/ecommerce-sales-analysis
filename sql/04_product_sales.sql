-- StockCode is the item identifier; administrative and non-merchandise codes are not silently removed.
SELECT stock_code,
       SUM(line_value_1e4) AS gross_purchase_1e4,
       SUM(quantity) AS purchase_quantity,
       COUNT(DISTINCT invoice_no) AS purchase_invoices,
       COUNT(DISTINCT description) AS observed_description_variants
FROM transaction_lines WHERE line_class='purchase'
GROUP BY stock_code
ORDER BY gross_purchase_1e4 DESC, stock_code;
