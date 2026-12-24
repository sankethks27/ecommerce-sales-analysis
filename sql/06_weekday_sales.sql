SELECT CAST(strftime('%w', invoice_date) AS INTEGER) AS weekday_number_sunday_zero,
       SUM(line_value_1e4) AS gross_purchase_1e4,
       COUNT(DISTINCT invoice_no) AS purchase_invoices,
       SUM(quantity) AS purchase_quantity
FROM transaction_lines WHERE line_class='purchase'
GROUP BY weekday_number_sunday_zero ORDER BY weekday_number_sunday_zero;
