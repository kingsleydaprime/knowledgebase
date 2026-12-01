-- orders database: the orders, and the orchestrator's record of every saga, saved after each step.
CREATE TABLE orders (id bigint PRIMARY KEY, phone text NOT NULL, dish text NOT NULL, portions int NOT NULL,
                     total_kobo int NOT NULL, status text NOT NULL);
CREATE TABLE sagas (
  id         bigint PRIMARY KEY,                  -- the order id
  data       jsonb NOT NULL,                      -- what every step needs
  step       int NOT NULL DEFAULT 0,              -- the next step to run (forward) or undo (back)
  direction  text NOT NULL DEFAULT 'forward' CHECK (direction IN ('forward', 'back')),
  status     text NOT NULL DEFAULT 'running' CHECK (status IN ('running', 'done', 'undone')),
  updated_at timestamptz NOT NULL DEFAULT now()
);
-- @payments
CREATE TABLE wallets (phone text PRIMARY KEY, balance_kobo int NOT NULL CHECK (balance_kobo >= 0));
CREATE TABLE payments (order_id bigint PRIMARY KEY, amount_kobo int NOT NULL, status text NOT NULL);
INSERT INTO wallets VALUES ('08011111111', 10000);
-- @kitchen
CREATE TABLE stock (dish text PRIMARY KEY, portions int NOT NULL CHECK (portions >= 0));
CREATE TABLE reservations (order_id bigint PRIMARY KEY, dish text NOT NULL, portions int NOT NULL);
INSERT INTO stock VALUES ('jollof', 5), ('egusi', 0);
