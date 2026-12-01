-- orders database. 'pending' is visible to everyone while the saga runs: other code must treat it as
-- "not yet", not as a real order.
CREATE TABLE orders (id bigint PRIMARY KEY, phone text NOT NULL, dish text NOT NULL, portions int NOT NULL,
                     total_kobo int NOT NULL, status text NOT NULL CHECK (status IN ('pending', 'confirmed', 'cancelled')));
-- @payments
CREATE TABLE wallets (phone text PRIMARY KEY, balance_kobo int NOT NULL CHECK (balance_kobo >= 0));
CREATE TABLE payments (order_id bigint PRIMARY KEY, amount_kobo int NOT NULL, status text NOT NULL);
INSERT INTO wallets VALUES ('08011111111', 10000), ('08022222222', 1000);
-- @kitchen
CREATE TABLE stock (dish text PRIMARY KEY, portions int NOT NULL CHECK (portions >= 0));
INSERT INTO stock VALUES ('jollof', 5), ('egusi', 0);
