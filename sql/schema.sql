-- SQLite. Values stored as integer ten-thousandths of GBP to avoid floating rounding drift.
CREATE TABLE transactions (
  line_id INTEGER PRIMARY KEY,
  invoice_no TEXT NOT NULL,
  stock_code TEXT NOT NULL,
  description TEXT,
  quantity INTEGER NOT NULL,
  invoice_date TEXT NOT NULL,
  unit_price_1e4 INTEGER NOT NULL,
  customer_id TEXT,
  country TEXT NOT NULL,
  exact_duplicate_after_first INTEGER NOT NULL CHECK (exact_duplicate_after_first IN (0,1))
);
CREATE INDEX idx_invoice ON transactions(invoice_no);
CREATE INDEX idx_date ON transactions(invoice_date);
CREATE INDEX idx_stock ON transactions(stock_code);
CREATE INDEX idx_customer ON transactions(customer_id);
CREATE VIEW transaction_lines AS
SELECT *,
       substr(invoice_date,1,7) AS month,
       quantity * unit_price_1e4 AS line_value_1e4,
       CASE WHEN unit_price_1e4 <= 0 OR quantity=0 THEN 'excluded_nonpositive_price_or_zero_qty'
            WHEN upper(substr(invoice_no,1,1))='C' AND quantity<0 THEN 'cancellation'
            WHEN upper(substr(invoice_no,1,1))='C' THEN 'other_adjustment'
            WHEN quantity>0 THEN 'purchase'
            ELSE 'other_adjustment' END AS line_class
FROM transactions;
