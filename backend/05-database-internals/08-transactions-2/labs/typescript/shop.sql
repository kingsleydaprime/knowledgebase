-- A small shop near closing time: one plate of jollof left. A payment must be for more than 0 kobo.
CREATE TABLE stock (dish text PRIMARY KEY, portions int NOT NULL CHECK (portions >= 0), version int NOT NULL DEFAULT 1);
CREATE TABLE orders (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, dish text NOT NULL, plates int NOT NULL);
CREATE TABLE payments (order_id bigint PRIMARY KEY REFERENCES orders, kobo int NOT NULL CHECK (kobo > 0));
INSERT INTO stock VALUES ('jollof', 1), ('suya', 4);
