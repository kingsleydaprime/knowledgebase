// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { scanned } from "./partitions.ts";

const pool = new pg.Pool({ max: 2 });
const file = (f: string) => readFileSync(new URL(f, import.meta.url), "utf8");
before(async () => {
  await pool.query(file("partitioned.sql"));
  await pool.query(file("fill.sql"));
  await pool.query("CREATE TABLE orders_flat AS SELECT * FROM orders"); // the same rows in one ordinary table
  await pool.query("VACUUM ANALYZE orders, orders_flat");
});
after(() => pool.end());
const rows = async (sql: string) => (await pool.query(sql)).rows;
const MARCH_REFUNDS = "WHERE status = 'refunded' AND created_at >= '2026-03-01 00:00+01' AND created_at < '2026-04-01 00:00+01'";
const ALL_MONTHS = Array.from({ length: 12 }, (_, i) => `orders_2026_${String(i + 1).padStart(2, "0")}`);

test("each order lands in its month's partition", async () => {
  const counts = await rows("SELECT tableoid::regclass::text AS t, count(*)::int AS n FROM orders GROUP BY 1 ORDER BY 1");
  assert.deepEqual(counts.map((r) => r.t), ALL_MONTHS);
  assert.equal(counts[2].n, 8928);                     // March: 31 days × 288 orders a day
  assert.equal(counts[1].n, 8064);                     // February: 28 × 288
  assert.equal(counts[11].n, 3809);                    // December: the orders stop on the 14th
  assert.equal(counts.reduce((s, r) => s + r.n, 0), 100000);
});

test("March's refunds: the whole 960-page table, or just March's 84 pages", async () => {
  assert.deepEqual(await scanned(pool, `SELECT count(*) FROM orders_flat ${MARCH_REFUNDS}`), { tables: ["orders_flat"], pages: 960 });
  assert.deepEqual(await scanned(pool, `SELECT count(*) FROM orders ${MARCH_REFUNDS}`), { tables: ["orders_2026_03"], pages: 84 });
  assert.equal((await rows(`SELECT count(*)::int AS n FROM orders ${MARCH_REFUNDS}`))[0].n, 179);
});

test("pruning works with parameters too", async () => {
  const r = await scanned(pool, "SELECT count(*) FROM orders WHERE created_at >= $1 AND created_at < $2",
                          ["2026-03-01 00:00+01", "2026-04-01 00:00+01"]);
  assert.deepEqual(r.tables, ["orders_2026_03"]);
});

test("no created_at in the query: every partition is read", async () => {
  const r = await scanned(pool, "SELECT count(*) FROM orders WHERE phone = '08000000042'");
  assert.deepEqual(r.tables, ALL_MONTHS);
  assert.equal(r.pages, 940);
});

test("a function around created_at hides it from pruning", async () => {
  const r = await scanned(pool, `SELECT count(*) FROM orders WHERE status = 'refunded'
    AND date_trunc('month', created_at AT TIME ZONE 'Africa/Lagos') = '2026-03-01'`);
  assert.equal(r.tables.length, 12);
});

test("an order with no partition is refused, until there's a default one", async () => {
  const late = "INSERT INTO orders VALUES (100001, '08000000001', 'paid', 100000, '2027-01-05 12:00+01')";
  await assert.rejects(pool.query(late), (e: any) => e.code === "23514" && /no partition/.test(e.message));
  await pool.query("CREATE TABLE orders_default PARTITION OF orders DEFAULT");
  await pool.query(late);
  assert.equal((await rows("SELECT tableoid::regclass::text AS t FROM orders WHERE id = 100001"))[0].t, "orders_default");
});
