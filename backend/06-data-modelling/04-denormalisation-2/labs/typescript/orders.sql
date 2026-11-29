CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text   NOT NULL,
  total_kobo bigint NOT NULL,
  created_at timestamptz NOT NULL
);
-- 100,000 orders, one every 5 minutes from 1 January 2026.
INSERT INTO orders
SELECT i, '080' || lpad((i % 20000)::text, 8, '0'), 100000 + (i % 7) * 50000,
       timestamptz '2026-01-01 00:00+01' + i * interval '5 minutes'
FROM generate_series(1, 100000) AS i;
VACUUM ANALYZE orders;
