-- 500 customers and 5,000 orders, 10 each.
CREATE TABLE customers (id bigint PRIMARY KEY, name text NOT NULL);
CREATE TABLE orders (id bigint PRIMARY KEY, customer_id bigint NOT NULL REFERENCES customers, dish text NOT NULL);
INSERT INTO customers SELECT i, 'Customer ' || i FROM generate_series(1, 500) AS i;
INSERT INTO orders SELECT i, 1 + i % 500, (ARRAY['jollof', 'egusi', 'suya'])[1 + i % 3] FROM generate_series(1, 5000) AS i;
