-- A payment for every paid order, and an index on status for the reports.
CREATE INDEX orders_status_idx ON orders (status);
CREATE TABLE payments (order_id bigint PRIMARY KEY, kobo int NOT NULL);
INSERT INTO payments SELECT id, 250000 FROM orders WHERE status = 'paid';
ANALYZE payments;
ANALYZE orders;
