SELECT line_class, COUNT(*) AS lines,
       SUM(line_value_1e4) AS raw_signed_value_1e4,
       SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS missing_customer_lines,
       SUM(CASE WHEN description IS NULL THEN 1 ELSE 0 END) AS missing_description_lines,
       SUM(exact_duplicate_after_first) AS exact_duplicate_after_first
FROM transaction_lines GROUP BY line_class ORDER BY line_class;
