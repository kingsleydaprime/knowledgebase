-- The write side: shaped for placing orders correctly, one fact in one place.
CREATE TABLE dishes (
  id         int PRIMARY KEY,
  name       text NOT NULL UNIQUE,
  price_kobo int NOT NULL
);
CREATE TABLE orders (
  id        bigserial PRIMARY KEY,
  phone     text NOT NULL,
  placed_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE order_items (
  order_id bigint NOT NULL REFERENCES orders,
  dish_id  int NOT NULL REFERENCES dishes,
  portions int NOT NULL CHECK (portions > 0)
);
CREATE INDEX ON order_items (order_id);
CREATE INDEX ON orders (placed_at);

-- The read side: one row per dish per day, shaped exactly like the sales screen. Nothing here is new
-- information; all of it can be worked out from the tables above.
CREATE TABLE dish_sales (
  day          date NOT NULL,
  dish         text NOT NULL,
  portions     int NOT NULL,
  takings_kobo bigint NOT NULL,
  PRIMARY KEY (day, dish)
);

INSERT INTO dishes VALUES (1, 'jollof', 1500), (2, 'egusi', 2000), (3, 'suya', 2500), (4, 'moi moi', 800),
                          (5, 'dodo', 600), (6, 'zobo', 500);
