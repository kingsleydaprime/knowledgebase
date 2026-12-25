ALTER TABLE users DROP CONSTRAINT users_role_check;
ALTER TABLE users ADD CONSTRAINT users_role_check CHECK (role IN ('customer', 'staff', 'admin', 'rider'));

ALTER TABLE orders ADD COLUMN rider_id bigint REFERENCES users (id);   -- empty until Mama sends somebody

CREATE TABLE chat_messages (
    order_id  bigint      NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    number    integer     NOT NULL,                       -- 1, 2, 3 … in each chat
    sender_id bigint      NOT NULL REFERENCES users (id),
    rider_id  bigint      REFERENCES users (id),          -- who was bringing the order then
    client_id text        NOT NULL,                       -- the phone's own name for this message
    text      text        NOT NULL CHECK (length(text) BETWEEN 1 AND 1000),
    sent_at   timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (order_id, number),
    UNIQUE (order_id, sender_id, client_id)               -- so nothing is kept twice
);
