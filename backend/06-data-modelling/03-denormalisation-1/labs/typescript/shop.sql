CREATE TABLE customers (
  phone text PRIMARY KEY,
  name  text NOT NULL
);
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text   NOT NULL REFERENCES customers,
  total_kobo bigint NOT NULL,
  created_at timestamptz NOT NULL
);
CREATE INDEX orders_phone_idx ON orders (phone);
INSERT INTO customers
SELECT '080' || lpad(c::text, 8, '0'), 'Customer ' || c FROM generate_series(0, 1999) AS c;
-- 50,000 orders, 25 a customer, spread through the year: customer 42's orders are 2,000 rows apart.
INSERT INTO orders
SELECT i, '080' || lpad((i % 2000)::text, 8, '0'), 100000 + (i % 7) * 50000,
       timestamptz '2026-01-01 00:00Z' + i * interval '10 minutes'
FROM generate_series(1, 50000) AS i;
VACUUM ANALYZE customers, orders;
