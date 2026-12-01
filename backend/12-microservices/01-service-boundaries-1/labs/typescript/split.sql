-- menu database: owned by the menu service. Nobody else connects to it.
CREATE TABLE dishes (id int PRIMARY KEY, name text NOT NULL, price_kobo int NOT NULL);
INSERT INTO dishes VALUES (1, 'jollof', 1500), (2, 'egusi', 2000), (3, 'suya', 2500);

-- orders database: owned by the orders service. order_items.dish_id points at a dish in another database,
-- so there's no foreign key: PostgreSQL can't check a row it can't see.
-- @orders
CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, total_kobo int NOT NULL);
CREATE TABLE order_items (order_id bigint NOT NULL REFERENCES orders, dish_id int NOT NULL, portions int NOT NULL);
-- The orders service's own copy of what it needs from the menu: just the price, kept up to date by events.
CREATE TABLE dish_prices (dish_id int PRIMARY KEY, price_kobo int NOT NULL, changed_at timestamptz NOT NULL);
