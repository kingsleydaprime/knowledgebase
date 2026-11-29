-- Lesson 09's tables, with two changes: every row records its bucket, so a bucket can be moved as a group,
-- and order ids are UUIDv7s, made on any shard without asking the others.
CREATE TABLE customers (
  phone  text PRIMARY KEY,
  name   text NOT NULL,
  bucket int  NOT NULL
);
CREATE TABLE orders (
  id     uuid PRIMARY KEY DEFAULT uuidv7(),
  phone  text NOT NULL REFERENCES customers,
  bucket int  NOT NULL,
  dish   text NOT NULL
);
CREATE INDEX ON customers (bucket);
CREATE INDEX ON orders (bucket);
CREATE INDEX ON orders (phone);
