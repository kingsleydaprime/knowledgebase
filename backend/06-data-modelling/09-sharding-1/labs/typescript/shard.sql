-- Every shard has the same tables. Each holds only its own customers and their orders.
CREATE TABLE customers (
  phone text PRIMARY KEY,
  name  text NOT NULL
);
CREATE TABLE orders (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  phone      text NOT NULL REFERENCES customers,
  dish       text NOT NULL,
  created_at timestamptz NOT NULL
);
CREATE INDEX ON orders (phone);
CREATE INDEX ON orders (created_at);
