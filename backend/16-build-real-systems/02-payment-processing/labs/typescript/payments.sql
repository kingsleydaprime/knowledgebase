CREATE TABLE payments (
  ref          text PRIMARY KEY,                 -- the provider's reference for this payment
  order_id     bigint NOT NULL,
  amount_kobo  int NOT NULL,
  status       text NOT NULL DEFAULT 'created'
               CHECK (status IN ('created', 'authorized', 'captured', 'refunded', 'failed'))
);
-- Every provider event applied, so a repeat is recognised and skipped.
CREATE TABLE provider_events (id text PRIMARY KEY, received_at timestamptz NOT NULL DEFAULT now());

-- Double-entry ledger: every movement of money is two or more entries that add up to zero. Money leaving
-- an account is negative, money arriving positive. A balance is the sum of an account's entries.
CREATE TABLE ledger (
  id          bigserial PRIMARY KEY,
  txn         text NOT NULL,                     -- the entries of one movement share this
  account     text NOT NULL,                     -- 'customer_card', 'mama_put_revenue', 'provider_fees'
  amount_kobo bigint NOT NULL
);
