-- Today's payments: 40 paid orders, 250,000 kobo (₦2,500) each.
CREATE TABLE payments (order_id bigint PRIMARY KEY, kobo int NOT NULL CHECK (kobo > 0));
INSERT INTO payments SELECT i, 250000 FROM generate_series(1, 40) AS i;
