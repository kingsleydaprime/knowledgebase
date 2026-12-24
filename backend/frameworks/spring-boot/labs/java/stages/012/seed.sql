INSERT INTO dishes (name, price_naira, available, portions_left)
SELECT * FROM (VALUES
  ('Jollof rice', 1500, true, 40),
  ('Beans and plantain', 1200, true, 25),
  ('Pounded yam and egusi', 2500, false, 0)
) AS v(name, price_naira, available, portions_left)
WHERE NOT EXISTS (SELECT 1 FROM dishes);
