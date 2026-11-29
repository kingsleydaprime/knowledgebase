CREATE TABLE orders (
  id    bigint PRIMARY KEY,
  items text NOT NULL            -- what was ordered, written out: 'fried rice x2, suya x1'
);
INSERT INTO orders
SELECT i, (ARRAY['jollof', 'fried rice', 'rice and beans', 'egusi'])[1 + i % 4] || ' x' || (1 + i % 3)
          || CASE WHEN i % 2 = 0 THEN ', suya x1' ELSE '' END
FROM generate_series(1, 1000) AS i;
