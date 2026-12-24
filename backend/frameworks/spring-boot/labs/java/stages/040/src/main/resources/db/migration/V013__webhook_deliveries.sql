CREATE TABLE webhook_deliveries (
  id              uuid        PRIMARY KEY,
  url             text        NOT NULL,
  body            text        NOT NULL,
  attempts        integer     NOT NULL DEFAULT 0,
  next_attempt_at timestamptz DEFAULT now(),
  delivered_at    timestamptz,
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);
-- Only the ones still to be sent, so this stays small. NULL means: no more tries.
CREATE INDEX webhook_deliveries_due_idx ON webhook_deliveries (next_attempt_at) WHERE next_attempt_at IS NOT NULL;
