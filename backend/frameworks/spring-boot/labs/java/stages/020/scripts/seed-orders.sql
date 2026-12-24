-- Local testing only: never run this against a real database.
WITH d AS (SELECT array_agg(id ORDER BY id) AS ids FROM dishes)
INSERT INTO orders (dish_id, quantity, total_naira, status, created_at)
SELECT d.ids[1 + g % array_length(d.ids, 1)],
       1 + g % 3,
       1500 * (1 + g % 3),
       CASE g % 1000 WHEN 0 THEN 'pending' WHEN 1 THEN 'ready' ELSE 'collected' END,
       now() - make_interval(secs => g * 30)
  FROM d, generate_series(1, 500000) AS g;

ANALYZE orders;
