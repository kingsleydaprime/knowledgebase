import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// The report, worked out from every order, every time someone opens it.
export const FROM_ORDERS = `
  SELECT (created_at AT TIME ZONE 'Africa/Lagos')::date::text AS day, count(*) AS orders, sum(total_kobo) AS takings_kobo
  FROM orders GROUP BY 1 ORDER BY 1`;

// The same report, read from the stored copy.
export const FROM_VIEW = "SELECT day::text AS day, orders, takings_kobo FROM daily_sales ORDER BY day";

// Work the copy out again. Plain REFRESH locks readers out while it runs;
// CONCURRENTLY lets them keep reading the old copy, but needs a unique index on the view.
export async function refresh(db: Db, concurrently = false) {
  await db.query(`REFRESH MATERIALIZED VIEW ${concurrently ? "CONCURRENTLY " : ""}daily_sales`);
}

export async function pagesRead(db: Db, sql: string): Promise<number> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  return top["Shared Hit Blocks"] + top["Shared Read Blocks"];
}
