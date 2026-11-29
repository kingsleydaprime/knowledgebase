-- 100,000 Mama Put orders: 20,000 customers with 5 orders each, one every 5 minutes from 1 January 2026.
-- The last 200 are still pending; the rest are paid.
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text NOT NULL,
  email      text NOT NULL,
  dish       text NOT NULL,
  status     text NOT NULL,
  created_at timestamptz NOT NULL
);
INSERT INTO orders
SELECT i,
       '080' || lpad((i % 20000)::text, 8, '0'),
       'Customer' || (i % 20000) || '@Mail.ng',
       (ARRAY['jollof', 'egusi', 'suya', 'moi moi', 'fried rice'])[1 + i % 5],
       CASE WHEN i > 99800 THEN 'pending' ELSE 'paid' END,
       timestamptz '2026-01-01 00:00Z' + i * interval '5 minutes'
FROM generate_series(1, 100000) AS i;
VACUUM ANALYZE orders;
