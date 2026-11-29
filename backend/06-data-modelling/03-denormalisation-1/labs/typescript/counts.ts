import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// The customers page: 20 customers, each with how many orders they've placed and what they've spent.
// Worked out from the orders every time:
export const PAGE_JOINED = `
  SELECT c.phone, c.name, count(o.id) AS order_count, sum(o.total_kobo) AS spent_kobo
  FROM (SELECT * FROM customers ORDER BY phone LIMIT 20) c
  JOIN orders o USING (phone)
  GROUP BY c.phone, c.name ORDER BY c.phone`;

// Read from the copies on the customer's own row:
export const PAGE_STORED = `
  SELECT phone, name, order_count, spent_kobo FROM customers ORDER BY phone LIMIT 20`;

// 8 KB pages a query touches, read from EXPLAIN (ANALYZE, BUFFERS) as in Indexes 1.
export async function pagesRead(db: Db, sql: string): Promise<number> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  return top["Shared Hit Blocks"] + top["Shared Read Blocks"];
}

// Customers whose copies no longer match their orders. Run it on a schedule: it should always be empty.
export async function drifted(db: Db) {
  const { rows } = await db.query(`
    SELECT c.phone, c.order_count AS stored, count(o.id)::int AS real
    FROM customers c LEFT JOIN orders o USING (phone)
    GROUP BY c.phone, c.order_count, c.spent_kobo
    HAVING c.order_count <> count(o.id) OR c.spent_kobo <> coalesce(sum(o.total_kobo), 0)
    ORDER BY c.phone`);
  return rows as { phone: string; stored: number; real: number }[];
}
