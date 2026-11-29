-- The same 100,000 orders as section 05, one every 5 minutes; one in 50 refunded.
INSERT INTO orders
SELECT i, '080' || lpad((i % 20000)::text, 8, '0'),
       CASE WHEN i % 50 = 0 THEN 'refunded' ELSE 'paid' END,
       100000 + (i % 7) * 50000,
       timestamptz '2026-01-01 00:00+01' + i * interval '5 minutes'
FROM generate_series(1, 100000) AS i;
