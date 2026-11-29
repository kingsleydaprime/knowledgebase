-- The daily sales report, worked out once and stored as a table you can read.
CREATE MATERIALIZED VIEW daily_sales AS
SELECT (created_at AT TIME ZONE 'Africa/Lagos')::date AS day,
       count(*)        AS orders,
       sum(total_kobo) AS takings_kobo
FROM orders
GROUP BY 1;
CREATE UNIQUE INDEX daily_sales_day ON daily_sales (day);
ANALYZE daily_sales;
