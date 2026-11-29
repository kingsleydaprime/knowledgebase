-- One logical table, split by month into 12 real tables. Rows go to the right one by created_at.
CREATE TABLE orders (
  id         bigint NOT NULL,
  phone      text   NOT NULL,
  status     text   NOT NULL,
  total_kobo bigint NOT NULL,
  created_at timestamptz NOT NULL
) PARTITION BY RANGE (created_at);

DO $$
DECLARE m timestamptz;
BEGIN
  FOR m IN SELECT generate_series(timestamptz '2026-01-01 00:00+01', '2026-12-01 00:00+01', interval '1 month') LOOP
    EXECUTE format('CREATE TABLE %I PARTITION OF orders FOR VALUES FROM (%L) TO (%L)',
                   'orders_' || to_char(m AT TIME ZONE 'Africa/Lagos', 'YYYY_MM'), m, m + interval '1 month');
  END LOOP;
END $$;
