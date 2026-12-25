-- Whom we ask "How was your food?", and when. One question for each order.
CREATE TABLE reviews (
  order_id    bigint PRIMARY KEY,
  event_id    uuid NOT NULL,
  customer_id bigint NOT NULL,
  ask_at      timestamptz NOT NULL,
  asked_at    timestamptz
);
CREATE INDEX reviews_due ON reviews (ask_at) WHERE asked_at IS NULL;
