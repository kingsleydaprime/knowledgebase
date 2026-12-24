CREATE TABLE idempotency_keys (
  user_id      bigint      NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  key          text        NOT NULL,
  fingerprint  text        NOT NULL,
  claimed_at   timestamptz NOT NULL DEFAULT now(),
  status       integer,          -- empty while the work is still going on
  body         text,
  location     text,
  PRIMARY KEY (user_id, key)
);

ALTER TABLE orders ADD COLUMN idempotency_key text;
CREATE UNIQUE INDEX orders_customer_key_idx ON orders (customer_id, idempotency_key);
