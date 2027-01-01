-- What happened to each paid order, with all that the kitchen wants to know. It's only ever added to.
CREATE TABLE order_history (
  number      bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id    bigint NOT NULL,
  dish        text NOT NULL,
  quantity    integer NOT NULL,
  status      text NOT NULL,
  delivery    boolean NOT NULL,
  paid_at     timestamptz NOT NULL,
  happened_at timestamptz NOT NULL DEFAULT now(),
  on_board_at timestamptz
);
CREATE INDEX order_history_waiting ON order_history (number) WHERE on_board_at IS NULL;

-- One line for each card, in the shape of the screen. Only the projector writes here.
CREATE TABLE kitchen_board (
  order_id bigint PRIMARY KEY,
  number   bigint NOT NULL,   -- the line of the history that this card shows
  place    text NOT NULL CHECK (place IN ('WAITING_FOR_RIDER', 'TO_COOK', 'READY', 'GONE')),
  dish     text NOT NULL,
  quantity integer NOT NULL,
  status   text NOT NULL,
  delivery boolean NOT NULL,
  paid_at  timestamptz NOT NULL
);
CREATE INDEX kitchen_board_open ON kitchen_board (paid_at, order_id) WHERE place <> 'GONE';

-- The orders that are open right now have no history yet, so we begin one.
INSERT INTO order_history (order_id, dish, quantity, status, delivery, paid_at)
SELECT orders.id, dishes.name, orders.quantity, orders.status, deliveries.order_id IS NOT NULL, orders.paid_at
FROM orders JOIN dishes ON dishes.id = orders.dish_id LEFT JOIN deliveries ON deliveries.order_id = orders.id
WHERE orders.paid_at IS NOT NULL AND orders.status IN ('awaiting_rider', 'pending', 'ready');
