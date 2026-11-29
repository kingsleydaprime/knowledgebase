// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { PAGE_JOINED, PAGE_STORED, drifted, pagesRead } from "./counts.ts";

const pool = new pg.Pool({ max: 4 });
after(() => pool.end());
const file = (f: string) => readFileSync(new URL(f, import.meta.url), "utf8");
async function statements(f: string) {
  for (const s of file(f).split(";\n")) if (s.trim()) await pool.query(s); // VACUUM can't run in a batch
}
beforeEach(async () => {
  await pool.query("DROP TABLE IF EXISTS orders, customers; DROP FUNCTION IF EXISTS keep_customer_totals");
  await statements("shop.sql");
});
const ADA = "08000000042";
const one = async (sql: string, p: unknown[] = []) => Object.values((await pool.query(sql, p)).rows[0])[0];
async function walBytes(sql: string) {
  const a = await one("SELECT pg_current_wal_insert_lsn()");
  await pool.query(sql);
  const b = await one("SELECT pg_current_wal_insert_lsn()");
  return Number(await one("SELECT pg_wal_lsn_diff($1, $2)", [b, a]));
}
const thousandOrders = (from: number) => `INSERT INTO orders
  SELECT ${from} + i, '080' || lpad((i % 2000)::text, 8, '0'), 100000, now() FROM generate_series(1, 1000) AS i`;

test("the customers page from the orders: 420 pages; from the copies: 22", async () => {
  assert.equal(await pagesRead(pool, PAGE_JOINED), 420);
  const joined = (await pool.query(PAGE_JOINED)).rows;
  await statements("denormalise.sql");
  assert.equal(await pagesRead(pool, PAGE_STORED), 22);
  const stored = (await pool.query(PAGE_STORED)).rows;
  assert.equal(joined.length, 20);
  assert.deepEqual(stored.map((r) => [r.phone, Number(r.order_count), r.spent_kobo]),
                   joined.map((r) => [r.phone, Number(r.order_count), r.spent_kobo]));
  assert.deepEqual(stored[0], { phone: "08000000000", name: "Customer 0", order_count: 25, spent_kobo: "6400000" });
});

test("drift: a delete path that forgets the copies, found by drifted()", async () => {
  await statements("denormalise.sql");
  assert.deepEqual(await drifted(pool), []);
  await pool.query("DELETE FROM orders WHERE id = 2042"); // the refunds screen, written before the copies existed
  assert.deepEqual(await drifted(pool), [{ phone: ADA, stored: 25, real: 24 }]);
});

test("the trigger keeps the copies right on every path", async () => {
  await statements("denormalise.sql");
  await pool.query(file("trigger.sql"));
  await pool.query("DELETE FROM orders WHERE id = 2042");
  await pool.query(thousandOrders(100_000));
  assert.deepEqual(await drifted(pool), []);
  assert.equal(await one("SELECT order_count FROM customers WHERE phone = $1", [ADA]), 25); // 25 - 1 + 1
});

test("what the trigger costs: about 1.8 times the WAL for 1,000 inserts", async () => {
  await statements("denormalise.sql");
  await pool.query(file("trigger.sql"));
  const withTrigger = await walBytes(thousandOrders(100_000));
  await pool.query("ALTER TABLE orders DISABLE TRIGGER orders_keep_totals");
  const without = await walBytes(thousandOrders(200_000));
  const ratio = withTrigger / without;
  assert.ok(ratio > 1.6 && ratio < 2.0, `ratio ${ratio}`);
  assert.equal((await drifted(pool)).length, 1000, "with the trigger off, every customer drifts");
});

async function waitingOnLock(pid: number) {
  const r = await pool.query("SELECT wait_event_type FROM pg_stat_activity WHERE pid = $1", [pid]);
  return r.rows[0]?.wait_event_type === "Lock";
}

test("the hot row: two orders for one customer wait for each other", async () => {
  await statements("denormalise.sql");
  await pool.query(file("trigger.sql"));
  const a = await pool.connect(), b = await pool.connect();
  const bPid = Number(await b.query("SELECT pg_backend_pid() AS p").then((r) => r.rows[0].p));
  await a.query("BEGIN");
  await a.query("INSERT INTO orders VALUES (900001, $1, 100000, now())", [ADA]);
  const second = b.query("INSERT INTO orders VALUES (900002, $1, 100000, now())", [ADA]);
  await new Promise((r) => setTimeout(r, 200));
  assert.equal(await waitingOnLock(bPid), true, "b waits for a's lock on Ada's customer row");
  await a.query("COMMIT");
  await second;
  assert.equal(await one("SELECT order_count FROM customers WHERE phone = $1", [ADA]), 27);
  a.release(); b.release();
});

test("without the copies, the same two orders don't wait", async () => {
  const a = await pool.connect(), b = await pool.connect();
  await a.query("BEGIN");
  await a.query("INSERT INTO orders VALUES (900001, $1, 100000, now())", [ADA]);
  await b.query("INSERT INTO orders VALUES (900002, $1, 100000, now())", [ADA]); // returns at once
  await a.query("COMMIT");
  a.release(); b.release();
});
