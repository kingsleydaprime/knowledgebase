CREATE TABLE dishes (
  dish     text PRIMARY KEY,
  portions int  NOT NULL
);
INSERT INTO dishes VALUES ('jollof', 1000), ('egusi', 1);

CREATE TABLE orders (
  id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  phone text NOT NULL,
  dish  text NOT NULL REFERENCES dishes
);

-- One row per piece of work to do later. A worker changes status from queued to running to done.
CREATE TABLE jobs (
  id      bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  kind    text        NOT NULL,
  payload jsonb       NOT NULL,
  status  text        NOT NULL DEFAULT 'queued',
  created timestamptz NOT NULL DEFAULT now()
);
-- Workers only ever look for queued jobs, oldest first: a small index of just those.
CREATE INDEX jobs_queued ON jobs (id) WHERE status = 'queued';
