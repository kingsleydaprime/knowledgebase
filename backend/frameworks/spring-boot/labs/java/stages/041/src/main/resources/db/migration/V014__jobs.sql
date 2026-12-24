CREATE TABLE jobs (
  id          bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kind        text        NOT NULL,
  about       text        NOT NULL,
  status      text        NOT NULL DEFAULT 'waiting'
              CHECK (status IN ('waiting', 'running', 'done', 'failed')),
  attempts    integer     NOT NULL DEFAULT 0,
  run_at      timestamptz NOT NULL DEFAULT now(),
  last_error  text,
  created_at  timestamptz NOT NULL DEFAULT now(),
  finished_at timestamptz,
  UNIQUE (kind, about)
);
CREATE INDEX jobs_due_idx ON jobs (kind, run_at) WHERE status IN ('waiting', 'running');

ALTER TABLE payments ADD COLUMN receipt_sent_at timestamptz;

-- The webhooks that still wait move to the new queue. From now on it counts their tries.
INSERT INTO jobs (kind, about, attempts, run_at)
  SELECT 'send-webhook', id::text, attempts, next_attempt_at
  FROM webhook_deliveries WHERE next_attempt_at IS NOT NULL;
ALTER TABLE webhook_deliveries
  DROP COLUMN attempts, DROP COLUMN next_attempt_at, DROP COLUMN last_error;
