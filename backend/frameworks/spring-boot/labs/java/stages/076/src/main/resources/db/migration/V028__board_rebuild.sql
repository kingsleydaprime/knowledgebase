-- For a delivery, "ready" isn't the end: somebody still has to pack it for the rider.
ALTER TABLE kitchen_board DROP CONSTRAINT kitchen_board_place_check;
ALTER TABLE kitchen_board ADD CONSTRAINT kitchen_board_place_check
  CHECK (place IN ('WAITING_FOR_RIDER', 'TO_COOK', 'TO_PACK', 'READY', 'GONE'));

-- The newest line of each order, for a rebuild. And who paid today, for the plates.
CREATE INDEX order_history_newest ON order_history (order_id, number DESC);
CREATE INDEX kitchen_board_paid ON kitchen_board (paid_at);
