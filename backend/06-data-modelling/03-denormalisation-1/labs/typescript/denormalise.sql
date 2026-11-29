-- Two copied facts: how many orders a customer has placed, and what they've spent in all.
ALTER TABLE customers ADD COLUMN order_count int NOT NULL DEFAULT 0,
                      ADD COLUMN spent_kobo bigint NOT NULL DEFAULT 0;
UPDATE customers c SET order_count = s.n, spent_kobo = s.spent
FROM (SELECT phone, count(*) AS n, sum(total_kobo) AS spent FROM orders GROUP BY phone) s
WHERE s.phone = c.phone;
VACUUM ANALYZE customers;
