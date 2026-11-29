CREATE TABLE dishes (dish text PRIMARY KEY, price_kobo int NOT NULL);
CREATE TABLE areas (area text PRIMARY KEY, fee_kobo int NOT NULL);
INSERT INTO dishes VALUES ('jollof', 250000), ('egusi', 300000), ('suya', 200000), ('moi moi', 80000), ('fried rice', 270000);
INSERT INTO areas SELECT a, 100000 + n * 10000
FROM unnest(ARRAY['Yaba', 'Ikeja', 'Lekki', 'Surulere', 'Ajah', 'Ikoyi', 'Maryland', 'Gbagada', 'Festac', 'Oshodi'])
     WITH ORDINALITY AS t (a, n);
