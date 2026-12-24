-- Aggregate known customers only; output grouped by purchase invoice count (no customer IDs exported).
WITH customer_orders AS (
   SELECT customer_id, COUNT(DISTINCT invoice_no) AS invoice_count,
          SUM(line_value_1e4) AS gross_purchase_1e4
   FROM transaction_lines WHERE line_class='purchase' AND customer_id IS NOT NULL
   GROUP BY customer_id
)
SELECT CASE WHEN invoice_count=1 THEN 'one_invoice' ELSE 'two_or_more_invoices' END AS customer_group,
       COUNT(*) AS customers,
       SUM(invoice_count) AS invoices_across_customers,
       SUM(gross_purchase_1e4) AS gross_purchase_1e4
FROM customer_orders
GROUP BY customer_group ORDER BY customer_group;
