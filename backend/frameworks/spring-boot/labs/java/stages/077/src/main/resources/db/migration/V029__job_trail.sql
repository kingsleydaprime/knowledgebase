-- The request because of which we wrote this job down. Null for jobs that the clock starts.
ALTER TABLE jobs ADD COLUMN request_id text;
