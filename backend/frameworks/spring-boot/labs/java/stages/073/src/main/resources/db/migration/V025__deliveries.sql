ALTER TABLE orders DROP CONSTRAINT orders_status_check;
ALTER TABLE orders ADD CONSTRAINT orders_status_check
  CHECK (status IN ('awaiting_rider', 'pending', 'ready', 'collected', 'cancelled'));

-- Where we are: one line for each order that somebody wants at home.
CREATE TABLE deliveries (
  order_id   bigint      PRIMARY KEY REFERENCES orders (id),
  address    text        NOT NULL,
  state      text        NOT NULL DEFAULT 'WANTED'
             CHECK (state IN ('WANTED', 'LOOKING', 'COMING', 'ON_THE_WAY', 'DELIVERED', 'CANCELLED')),
  attempt    integer     NOT NULL DEFAULT 1,
  booking_id text,
  changed_at timestamptz NOT NULL DEFAULT now()
);

-- How we got there: everything that we heard, even what changed nothing.
CREATE TABLE delivery_diary (
  id         bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id   bigint      NOT NULL REFERENCES deliveries (order_id),
  heard_at   timestamptz NOT NULL DEFAULT now(),
  news       text        NOT NULL,
  from_state text        NOT NULL,
  to_state   text        NOT NULL
);
CREATE INDEX delivery_diary_order_idx ON delivery_diary (order_id, id);
