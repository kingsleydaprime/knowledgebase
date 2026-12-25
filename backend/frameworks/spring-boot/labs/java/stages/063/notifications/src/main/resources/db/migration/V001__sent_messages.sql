-- What we sent, and because of which event. The key makes sure that one event never sends the same message twice.
CREATE TABLE sent_messages (
  event_id    uuid NOT NULL,
  kind        text NOT NULL,
  customer_id bigint NOT NULL,
  sent_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (event_id, kind)
);
