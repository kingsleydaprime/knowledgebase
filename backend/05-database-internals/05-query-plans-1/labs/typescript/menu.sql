-- The menu: 5 dishes and their prices in kobo.
CREATE TABLE menu (dish text PRIMARY KEY, price_kobo int NOT NULL);
INSERT INTO menu VALUES ('jollof', 250000), ('egusi', 300000), ('suya', 200000), ('moi moi', 120000), ('fried rice', 270000);
ANALYZE menu;
