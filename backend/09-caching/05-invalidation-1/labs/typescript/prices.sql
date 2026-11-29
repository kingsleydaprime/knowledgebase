CREATE TABLE dishes (
  dish       text PRIMARY KEY,
  price_kobo int  NOT NULL,
  version    int  NOT NULL DEFAULT 1     -- goes up by 1 on every change
);
INSERT INTO dishes (dish, price_kobo) VALUES ('jollof', 250000), ('egusi', 300000), ('suya', 200000);
