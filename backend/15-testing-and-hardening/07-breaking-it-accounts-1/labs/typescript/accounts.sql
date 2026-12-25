CREATE TABLE customers (
  id            bigserial PRIMARY KEY,
  email         text NOT NULL,
  password_hash text NOT NULL,
  failed_logins int NOT NULL DEFAULT 0,
  locked_until  timestamptz
);
-- One account per email, whatever its case: Ada@MamaPut.example and ada@mamaput.example are the same person.
CREATE UNIQUE INDEX customers_email ON customers (lower(email));

-- Reset links are stored as a hash of the token, so a leaked database can't be used to reset anyone.
CREATE TABLE reset_links (
  token_hash  text PRIMARY KEY,
  customer_id bigint NOT NULL REFERENCES customers,
  created_at  timestamptz NOT NULL,
  used_at     timestamptz
);
