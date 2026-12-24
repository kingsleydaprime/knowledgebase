CREATE TABLE reconciliation_reports (
  day         date        PRIMARY KEY,   -- a day in Lagos
  matched     integer     NOT NULL,
  settled     integer     NOT NULL,      -- payments we hadn't heard of until now
  problems    jsonb       NOT NULL,      -- [] on a good day
  finished_at timestamptz NOT NULL DEFAULT now()
);
