CREATE TABLE customers (
  phone   text PRIMARY KEY,
  name    text NOT NULL,
  address text NOT NULL
);
CREATE TABLE dishes (
  dish       text PRIMARY KEY,
  price_kobo int  NOT NULL
);
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text NOT NULL REFERENCES customers,
  dish       text NOT NULL REFERENCES dishes,
  plates     int  NOT NULL,
  created_at timestamptz NOT NULL
);
INSERT INTO customers
SELECT '080' || lpad(c::text, 8, '0'), 'Customer ' || c, c || ' Herbert Macaulay Way, Yaba, Lagos'
FROM generate_series(0, 1999) AS c;
INSERT INTO dishes VALUES ('jollof', 250000), ('egusi', 300000), ('suya', 200000),
                          ('moi moi', 80000), ('fried rice', 270000);
INSERT INTO orders
SELECT i, '080' || lpad(((i - 1) / 5)::text, 8, '0'),
       (ARRAY['jollof', 'egusi', 'suya', 'moi moi', 'fried rice'])[1 + i % 5],
       1 + i % 3,
       timestamptz '2025-01-01 00:00Z' + i * interval '1 hour'
FROM generate_series(1, 10000) AS i;
VACUUM ANALYZE customers, dishes, orders;
