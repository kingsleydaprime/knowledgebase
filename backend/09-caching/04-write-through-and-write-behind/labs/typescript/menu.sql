CREATE TABLE dishes (
  dish       text PRIMARY KEY,
  price_kobo int  NOT NULL,
  portions   int  NOT NULL
);
INSERT INTO dishes VALUES ('jollof', 250000, 40), ('egusi', 300000, 25), ('suya', 200000, 60),
                          ('moi moi', 80000, 30), ('fried rice', 270000, 35);
CREATE TABLE dish_views (
  dish  text PRIMARY KEY REFERENCES dishes,
  views bigint NOT NULL DEFAULT 0
);
INSERT INTO dish_views (dish) SELECT dish FROM dishes;
