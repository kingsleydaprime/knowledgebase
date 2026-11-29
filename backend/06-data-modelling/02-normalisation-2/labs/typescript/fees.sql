CREATE TABLE orders (
  id        bigint PRIMARY KEY,
  phone     text NOT NULL,
  area      text NOT NULL,
  fee_kobo  int  NOT NULL        -- the delivery fee: it depends on the area, not on the order
);
INSERT INTO orders
SELECT i, '080' || lpad((i % 200)::text, 8, '0'), a.area, a.fee_kobo
FROM generate_series(1, 1000) AS i
JOIN (VALUES (0, 'Yaba', 100000), (1, 'Ikeja', 150000), (2, 'Lekki', 250000), (3, 'Surulere', 120000))
     AS a (n, area, fee_kobo) ON a.n = i % 4;
