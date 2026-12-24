CREATE TABLE daily_summaries (
  day         date        PRIMARY KEY,
  paid_orders integer     NOT NULL,
  total_naira bigint      NOT NULL,
  sent_at     timestamptz
);
