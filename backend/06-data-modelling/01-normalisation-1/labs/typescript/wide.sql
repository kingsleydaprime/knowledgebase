CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text NOT NULL,
  name       text NOT NULL,
  address    text NOT NULL,
  dish       text NOT NULL,
  price_kobo int  NOT NULL,
  plates     int  NOT NULL,
  created_at timestamptz NOT NULL
);
INSERT INTO orders
SELECT i,
       '080' || lpad(((i - 1) / 5)::text, 8, '0'),
       'Customer ' || (i - 1) / 5,
       ((i - 1) / 5) || ' Herbert Macaulay Way, Yaba, Lagos',
       d.dish, d.price_kobo,
       1 + i % 3,
       timestamptz '2025-01-01 00:00Z' + i * interval '1 hour'
FROM generate_series(1, 10000) AS i
JOIN (VALUES (0, 'jollof', 250000), (1, 'egusi', 300000), (2, 'suya', 200000),
             (3, 'moi moi', 80000), (4, 'fried rice', 270000)) AS d (n, dish, price_kobo) ON d.n = i % 5;
VACUUM ANALYZE orders;
