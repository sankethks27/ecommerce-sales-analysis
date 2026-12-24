-- Extra exercise: JOIN country-month aggregates to total-month aggregates.
-- Uses two CTE relations at different grains; results establish each market's
-- monthly contribution to gross positive purchase value.
WITH market_month AS (
  SELECT month,country,SUM(line_value_1e4) AS gross_1e4
  FROM transaction_lines WHERE line_class='purchase'
  GROUP BY month,country
), month_total AS (
  SELECT month,SUM(gross_1e4) AS total_gross_1e4 FROM market_month GROUP BY month
)
SELECT m.month,m.country,m.gross_1e4/10000.0 AS market_gross_gbp,
       100.0*m.gross_1e4/t.total_gross_1e4 AS share_of_month_pct
FROM market_month m
JOIN month_total t ON m.month=t.month
ORDER BY m.month,m.gross_1e4 DESC,m.country;
