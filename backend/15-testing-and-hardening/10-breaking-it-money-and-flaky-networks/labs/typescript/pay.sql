CREATE TABLE orders (id bigint PRIMARY KEY, total_kobo int NOT NULL, status text NOT NULL DEFAULT 'unpaid');
-- One row per payment attempt the customer meant once. The key comes from the app, made once per checkout,
-- and sent again on every retry, refresh or double tap.
CREATE TABLE payments (
  idempotency_key text PRIMARY KEY,
  order_id        bigint NOT NULL REFERENCES orders,
  status          text NOT NULL,          -- 'charging', then 'paid' or 'failed'
  charge_id       text
);
INSERT INTO orders VALUES (1, 3000), (2, 3000), (3, 3000), (4, 3000);
