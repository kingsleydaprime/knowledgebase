-- The write side, as in CQRS 1, plus a table of events: one row for each order, written in the same
-- transaction, saying what happened in terms the read side can use without looking anything up.
CREATE TABLE dishes (id int PRIMARY KEY, name text NOT NULL UNIQUE, price_kobo int NOT NULL);
CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, placed_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE order_items (order_id bigint NOT NULL REFERENCES orders, dish_id int NOT NULL REFERENCES dishes,
                          portions int NOT NULL CHECK (portions > 0));
CREATE TABLE order_events (
  id   bigserial PRIMARY KEY,
  tx   xid8 NOT NULL DEFAULT pg_current_xact_id(),   -- the transaction that wrote it
  type text NOT NULL,
  data jsonb NOT NULL
);

-- The read side, now updated later by a projector, which remembers how far it has got.
CREATE TABLE dish_sales (day date NOT NULL, dish text NOT NULL, portions int NOT NULL, takings_kobo bigint NOT NULL,
                         PRIMARY KEY (day, dish));
CREATE TABLE projector (name text PRIMARY KEY, last_id bigint NOT NULL, below_tx xid8 NOT NULL);
INSERT INTO projector VALUES ('dish_sales', 0, '0');

INSERT INTO dishes VALUES (1, 'jollof', 1500), (2, 'egusi', 2000), (3, 'suya', 2500), (4, 'moi moi', 800),
                          (5, 'dodo', 600), (6, 'zobo', 500);
