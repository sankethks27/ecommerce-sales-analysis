SELECT country,
       SUM(line_value_1e4) AS gross_purchase_1e4,
       COUNT(DISTINCT invoice_no) AS purchase_invoices,
       SUM(quantity) AS purchase_quantity,
       COUNT(DISTINCT customer_id) AS identified_customers
FROM transaction_lines WHERE line_class='purchase'
GROUP BY country
ORDER BY gross_purchase_1e4 DESC, country;
