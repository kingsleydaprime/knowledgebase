CREATE TABLE orders (
  id    bigint PRIMARY KEY,
  phone text NOT NULL,
  dish  text NOT NULL
);
INSERT INTO orders SELECT i, '080' || lpad((i % 2000)::text, 8, '0'), 'jollof' FROM generate_series(1, 10000) AS i;
