CREATE TABLE payments (
  id          bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id    bigint      NOT NULL REFERENCES orders (id),
  reference   text        NOT NULL UNIQUE,
  amount_kobo integer     NOT NULL CHECK (amount_kobo > 0),
  status      text        NOT NULL DEFAULT 'started'
              CHECK (status IN ('started', 'succeeded', 'failed')),
  created_at  timestamptz NOT NULL DEFAULT now(),
  settled_at  timestamptz
);
CREATE INDEX payments_order_id_idx ON payments (order_id);

ALTER TABLE orders ADD COLUMN paid_at timestamptz;
