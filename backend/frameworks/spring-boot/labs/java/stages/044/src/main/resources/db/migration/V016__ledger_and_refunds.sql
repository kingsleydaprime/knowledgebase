CREATE TABLE ledger_movements (
  id         bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  reference  text        NOT NULL UNIQUE,   -- 'capture:mp-42-…' or 'refund:7', so nothing is written down twice
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE ledger_entries (
  movement_id bigint NOT NULL REFERENCES ledger_movements (id),
  account     text   NOT NULL CHECK (account IN ('customers', 'mama_put', 'paystack_fees')),
  amount_kobo bigint NOT NULL,
  PRIMARY KEY (movement_id, account)
);

-- What was paid before today. Nobody kept the fees, so for these payments they're missing.
INSERT INTO ledger_movements (reference, created_at)
  SELECT 'capture:' || reference, coalesce(settled_at, created_at) FROM payments WHERE status = 'succeeded';
INSERT INTO ledger_entries (movement_id, account, amount_kobo)
  SELECT m.id, side.account, side.sign * p.amount_kobo
  FROM payments p JOIN ledger_movements m ON m.reference = 'capture:' || p.reference
  CROSS JOIN (VALUES ('customers', -1), ('mama_put', 1), ('paystack_fees', 0)) AS side (account, sign);

-- From here on, lines can only be added.
CREATE FUNCTION refuse_ledger_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'the ledger never changes: add a movement that corrects it';
END $$;
CREATE TRIGGER ledger_movements_never_change BEFORE UPDATE OR DELETE OR TRUNCATE ON ledger_movements
  EXECUTE FUNCTION refuse_ledger_change();
CREATE TRIGGER ledger_entries_never_change BEFORE UPDATE OR DELETE OR TRUNCATE ON ledger_entries
  EXECUTE FUNCTION refuse_ledger_change();

CREATE TABLE refunds (
  id           bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  payment_id   bigint      NOT NULL REFERENCES payments (id),
  amount_kobo  integer     NOT NULL CHECK (amount_kobo > 0),
  reason       text        NOT NULL CHECK (reason IN ('not-needed', 'staff')),
  requested_by bigint      REFERENCES users (id),
  status       text        NOT NULL DEFAULT 'requested'
               CHECK (status IN ('requested', 'sending', 'pending', 'processed', 'failed')),
  provider_id  text        UNIQUE,
  created_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX refunds_payment_id_idx ON refunds (payment_id);
