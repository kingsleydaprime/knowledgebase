CREATE TABLE customers (id bigserial PRIMARY KEY, email text NOT NULL UNIQUE, address text NOT NULL);
-- Sessions kept in the database: logging out deletes one, and deleting the customer deletes them all.
CREATE TABLE sessions (
  id          text PRIMARY KEY,
  customer_id bigint NOT NULL REFERENCES customers ON DELETE CASCADE,
  expires_at  timestamptz NOT NULL
);
INSERT INTO customers (email, address) VALUES ('ada@mamaput.example', '12 Herbert Macaulay Way');
