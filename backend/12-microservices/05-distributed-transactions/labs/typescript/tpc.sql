-- orders database
CREATE TABLE orders (id bigint PRIMARY KEY, phone text NOT NULL, total_kobo int NOT NULL);
-- @payments
-- payments database: each customer's Mama Put wallet.
CREATE TABLE wallets (phone text PRIMARY KEY, balance_kobo int NOT NULL CHECK (balance_kobo >= 0));
INSERT INTO wallets VALUES ('08011111111', 10000), ('08022222222', 1000);
