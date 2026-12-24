-- One row for each bucket that isn't full. A bucket without a row is full.
CREATE TABLE buckets (
    key     text        PRIMARY KEY,
    full_at timestamptz NOT NULL
);
