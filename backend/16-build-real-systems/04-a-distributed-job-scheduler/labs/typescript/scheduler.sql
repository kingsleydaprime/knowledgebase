-- One row per recurring job. next_due is the next slot; lease_until and run_id are set while a run is going.
CREATE TABLE schedules (
  name        text PRIMARY KEY,
  every_s     int NOT NULL CHECK (every_s > 0),
  lease_s     int NOT NULL CHECK (lease_s > 0),     -- the longest a run may take before another copy may start one
  next_due    timestamptz NOT NULL,
  lease_until timestamptz,
  run_id      bigint
);

-- One row per run. The unique index means one run per slot, whatever the copies do.
CREATE TABLE runs (
  id       bigserial PRIMARY KEY,
  schedule text NOT NULL REFERENCES schedules (name),
  due      timestamptz NOT NULL,
  copy     text NOT NULL,
  started  timestamptz NOT NULL,
  finished timestamptz,
  UNIQUE (schedule, due)
);
