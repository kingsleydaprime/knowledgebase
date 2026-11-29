CREATE TABLE dishes (
  dish       text PRIMARY KEY,
  price_kobo int  NOT NULL       -- what the dish costs today
);
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  created_at timestamptz NOT NULL
);
CREATE TABLE order_items (
  order_id   bigint REFERENCES orders,
  dish       text   REFERENCES dishes,
  plates     int    NOT NULL,
  price_kobo int    NOT NULL,    -- what this order paid for one plate
  PRIMARY KEY (order_id, dish)
);
-- Jollof went up from ₦2,500 to ₦3,000 on 1 January 2026.
INSERT INTO dishes VALUES ('jollof', 300000), ('fried rice', 270000), ('rice and beans', 150000), ('egusi', 300000);
INSERT INTO orders
SELECT i, timestamptz '2025-12-01 00:00Z' + i * interval '1 hour' FROM generate_series(1, 1000) AS i;
INSERT INTO order_items
SELECT o.id, d.dish, 1 + o.id % 3,
       CASE WHEN d.dish = 'jollof' AND o.created_at < '2026-01-01 00:00Z' THEN 250000 ELSE d.price_kobo END
FROM orders o
JOIN (SELECT dish, price_kobo, row_number() OVER (ORDER BY dish) - 1 AS n FROM dishes) d ON d.n = o.id % 4;
