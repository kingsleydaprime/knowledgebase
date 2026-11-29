// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { FROM_ORDERS, FROM_VIEW, pagesRead, refresh } from "./report.ts";

const pool = new pg.Pool({ max: 4 });
async function statements(f: string) {
  for (const s of readFileSync(new URL(f, import.meta.url), "utf8").split(";\n")) if (s.trim()) await pool.query(s);
}
before(async () => { await statements("orders.sql"); await statements("daily.sql"); });
after(() => pool.end());
const rows = async (sql: string) => (await pool.query(sql)).rows;

async function waitingOnLock(pid: number) {
  const r = await pool.query("SELECT wait_event_type FROM pg_stat_activity WHERE pid = $1", [pid]);
  return r.rows[0]?.wait_event_type === "Lock";
}
const pidOf = async (c: pg.PoolClient) => Number((await c.query("SELECT pg_backend_pid() AS p")).rows[0].p);

test("the report from 100,000 orders reads all 834 pages; from the view, all 4", async () => {
  assert.equal(await pagesRead(pool, FROM_ORDERS), 834);
  assert.equal(Number((await rows("SELECT pg_relation_size('orders') / 8192 AS n"))[0].n), 834);
  assert.equal(await pagesRead(pool, FROM_VIEW), 4);
  assert.equal(Number((await rows("SELECT pg_relation_size('daily_sales') / 8192 AS n"))[0].n), 4);
  const live = await rows(FROM_ORDERS), stored = await rows(FROM_VIEW);
  assert.equal(live.length, 348);
  assert.deepEqual(stored, live);
  assert.deepEqual(live[0], { day: "2026-01-01", orders: "287", takings_kobo: "71750000" });
  assert.deepEqual(live.at(-1), { day: "2026-12-14", orders: "65", takings_kobo: "16400000" });
});

test("the view is a copy: a new order isn't in it until a refresh", async () => {
  await pool.query("INSERT INTO orders VALUES (100001, '08000000001', 500000, '2026-12-14 10:00+01')");
  assert.equal((await rows(FROM_VIEW)).at(-1).orders, "65");
  await refresh(pool);
  assert.equal((await rows(FROM_VIEW)).at(-1).orders, "66");
  assert.deepEqual(await rows(FROM_VIEW), await rows(FROM_ORDERS));
});

test("a plain refresh locks readers out until it finishes", async () => {
  const a = await pool.connect(), b = await pool.connect();
  const bPid = await pidOf(b);
  await a.query("BEGIN");
  await refresh(a);                          // holds its lock until COMMIT
  const read = b.query(FROM_VIEW);
  await new Promise((r) => setTimeout(r, 200));
  assert.equal(await waitingOnLock(bPid), true);
  await a.query("COMMIT");
  assert.equal((await read).rows.length, 348);
  a.release(); b.release();
});

test("REFRESH CONCURRENTLY lets readers carry on with the old copy", async () => {
  const a = await pool.connect(), b = await pool.connect();
  await a.query("BEGIN");
  await refresh(a, true);
  assert.equal((await b.query(FROM_VIEW)).rows.length, 348); // answered at once
  await a.query("COMMIT");
  a.release(); b.release();
});

test("CONCURRENTLY needs a unique index on the view", async () => {
  await pool.query("DROP INDEX daily_sales_day");
  await assert.rejects(refresh(pool, true), (e: any) => e.code === "55000" && /concurrently/.test(e.message));
  await pool.query("CREATE UNIQUE INDEX daily_sales_day ON daily_sales (day)");
  await refresh(pool, true);
});
