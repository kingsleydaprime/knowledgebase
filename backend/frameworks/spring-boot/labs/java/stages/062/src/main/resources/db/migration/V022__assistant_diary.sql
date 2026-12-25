-- Every order that an assistant tried to place, and for whom. If the order exists, its key is 'quote-' and the quote_id.
CREATE TABLE assistant_orders (
  quote_id    text PRIMARY KEY,
  user_id     bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  app         text NOT NULL,
  total_naira int NOT NULL,
  at          timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX assistant_orders_day ON assistant_orders (user_id, at);

-- Every tool that an assistant used for somebody. Not what it asked, and not what we answered.
CREATE TABLE assistant_calls (
  id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id  bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  app      text NOT NULL,
  tool     text NOT NULL,
  result   text NOT NULL,
  order_id bigint,
  at       timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX assistant_calls_newest ON assistant_calls (user_id, id DESC);
CREATE INDEX assistant_calls_old ON assistant_calls (at);
