CREATE TABLE customers (id bigserial PRIMARY KEY, email text NOT NULL, name text NOT NULL,
                        password_hash text NOT NULL, staff_notes text);
CREATE TABLE orders (id bigserial PRIMARY KEY, customer_id bigint NOT NULL REFERENCES customers, total_kobo int NOT NULL);
-- Emails waiting to go out, written in the same transaction as what they're about (The Outbox 1).
CREATE TABLE emails (id bigserial PRIMARY KEY, to_address text NOT NULL, template text NOT NULL,
                     status text NOT NULL DEFAULT 'pending', attempts int NOT NULL DEFAULT 0);
