-- Lesson 01's jobs table, plus what a worker needs to survive crashes and failures.
ALTER TABLE jobs
  ADD COLUMN attempts     int         NOT NULL DEFAULT 0,      -- how many times a worker has claimed it
  ADD COLUMN run_at       timestamptz NOT NULL DEFAULT now(),  -- not before this: how a retry waits
  ADD COLUMN locked_by    text,                                -- the worker that holds it now
  ADD COLUMN locked_until timestamptz,                         -- its lease: after this, another worker may take it
  ADD COLUMN last_error   text;
DROP INDEX jobs_queued;
CREATE INDEX jobs_waiting ON jobs (run_at) WHERE status = 'queued';
CREATE INDEX jobs_leased ON jobs (locked_until) WHERE status = 'running';
