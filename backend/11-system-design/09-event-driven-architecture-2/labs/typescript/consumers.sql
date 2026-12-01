-- Loyalty: 10 points for every order. `processed` remembers which events this subscriber has already applied.
CREATE TABLE loyalty_points (phone text PRIMARY KEY, points int NOT NULL);
CREATE TABLE processed (subscriber text NOT NULL, event_id bigint NOT NULL, PRIMARY KEY (subscriber, event_id));

-- The tracking page: one row per order with its latest status, and the sequence number of the event that set it.
CREATE TABLE order_status (order_id bigint PRIMARY KEY, status text NOT NULL, seq int NOT NULL);
