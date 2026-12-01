CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, placed_at timestamptz NOT NULL DEFAULT now());

-- What happened, written with the order.
CREATE TABLE events (
  id   bigserial PRIMARY KEY,
  type text NOT NULL,
  data jsonb NOT NULL,
  at   timestamptz NOT NULL DEFAULT now()
);

-- Which subscriber has handled which event. Each subscriber looks for events it has no row for, so it never
-- moves past one that committed late (CQRS 2's trap), and one subscriber being down holds up nobody else.
CREATE TABLE deliveries (
  subscriber text NOT NULL,
  event_id   bigint NOT NULL REFERENCES events,
  PRIMARY KEY (subscriber, event_id)
);
