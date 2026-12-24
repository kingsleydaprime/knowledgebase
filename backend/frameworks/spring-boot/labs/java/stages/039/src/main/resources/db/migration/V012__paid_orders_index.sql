-- The kitchen's summary now adds up the orders paid today.
CREATE INDEX orders_paid_at_idx ON orders (paid_at) WHERE paid_at IS NOT NULL;
