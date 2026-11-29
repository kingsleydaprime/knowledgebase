CREATE TABLE orders (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  phone      text   NOT NULL,
  dish       text   NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO orders (phone, dish)
SELECT '080' || lpad((i % 200)::text, 8, '0'), (ARRAY['jollof', 'egusi', 'suya'])[1 + i % 3]
FROM generate_series(1, 1000) AS i;
