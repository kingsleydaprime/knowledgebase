CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, total_kobo int NOT NULL);

-- The outbox: events waiting to be published, written in the same transaction as the change they describe.
-- The relay publishes each one to the broker and then marks it sent.
CREATE TABLE outbox (
  id      bigserial PRIMARY KEY,
  topic   text NOT NULL,
  payload jsonb NOT NULL,
  sent_at timestamptz
);
CREATE INDEX outbox_unsent ON outbox (id) WHERE sent_at IS NULL;

-- Wake the relay the moment an outbox row is committed, instead of making it ask every second.
-- NOTIFY is delivered at COMMIT, and not at all if the transaction rolls back.
CREATE FUNCTION outbox_notify() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  PERFORM pg_notify('outbox', '');
  RETURN NULL;
END $$;
CREATE TRIGGER outbox_notify AFTER INSERT ON outbox FOR EACH STATEMENT EXECUTE FUNCTION outbox_notify();
