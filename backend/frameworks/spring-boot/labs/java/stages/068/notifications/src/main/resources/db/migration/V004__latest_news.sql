-- When the last thing happened to an order, as far as we have heard. What is older comes too late.
CREATE TABLE latest_news (
  order_id    bigint PRIMARY KEY,
  happened_at timestamptz NOT NULL
);
