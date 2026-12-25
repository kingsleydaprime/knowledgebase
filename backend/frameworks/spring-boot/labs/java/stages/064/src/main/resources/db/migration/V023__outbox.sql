-- What we want to tell other programs. The relay takes it from here to the stream.
CREATE TABLE outbox (
  number       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  event        text NOT NULL,
  said_at      timestamptz NOT NULL DEFAULT now(),
  passed_on_at timestamptz
);
CREATE INDEX outbox_waiting ON outbox (number) WHERE passed_on_at IS NULL;
CREATE INDEX outbox_old ON outbox (passed_on_at);
