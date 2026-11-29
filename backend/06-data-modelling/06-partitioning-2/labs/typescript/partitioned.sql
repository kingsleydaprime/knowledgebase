-- Lesson 05's table, now with a primary key. It has to include created_at, the partition key.
CREATE TABLE orders (
  id         bigint NOT NULL,
  phone      text   NOT NULL,
  status     text   NOT NULL,
  total_kobo bigint NOT NULL,
  created_at timestamptz NOT NULL,
  PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);
