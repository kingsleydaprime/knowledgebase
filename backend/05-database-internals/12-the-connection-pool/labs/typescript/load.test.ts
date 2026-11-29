// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { test } from "node:test";
import assert from "node:assert/strict";
import pg from "pg";
import { burst, poolState } from "./load.ts";

const slowest = (r: { total: number }[]) => Math.max(...r.map((x) => x.total));
const waitedMost = (r: { waited: number }[]) => Math.max(...r.map((x) => x.waited));

test("20 requests of 100 ms through a pool of 5: they go in 4 waves, the last waits about 300 ms", async () => {
  const pool = new pg.Pool({ max: 5 });
  await burst(pool, 5, 1); // open the 5 connections first, so we measure waiting, not connecting
  const r = await burst(pool, 20, 100);
  assert.ok(slowest(r) > 400 && slowest(r) < 600, `${slowest(r)}`);
  assert.ok(waitedMost(r) > 290 && waitedMost(r) < 450, `${waitedMost(r)}`);
  assert.equal(r.filter((x) => x.waited < 20).length, 5); // only the first 5 got a connection straight away
  await pool.end();
});

test("the same 20 through a pool of 20: one wave, about 100 ms", async () => {
  const pool = new pg.Pool({ max: 20 });
  await burst(pool, 20, 1);
  const r = await burst(pool, 20, 100);
  assert.ok(slowest(r) > 100 && slowest(r) < 200, `${slowest(r)}`);
  await pool.end();
});

test("a request that never releases its client: 5 leaks and the pool is empty for good", async () => {
  const pool = new pg.Pool({ max: 5, connectionTimeoutMillis: 300 });
  for (let i = 0; i < 5; i++) {
    const db = await pool.connect();
    await db.query("SELECT 1"); // ...and then an early return skips db.release()
  }
  assert.deepEqual(poolState(pool), { open: 5, idle: 0, waiting: 0 });
  await assert.rejects(pool.query("SELECT 1"), /timeout exceeded when trying to connect/);
  // The leaked clients are still checked out, so pool.end() would wait for them forever. Close them directly.
  for (const c of (pool as any)._clients) c.end();
});

test("every pool opens its own connections: the database counts them all", async () => {
  const servers = [new pg.Pool({ max: 10 }), new pg.Pool({ max: 10 }), new pg.Pool({ max: 10 })];
  await Promise.all(servers.map((p) => burst(p, 10, 50)));
  const probe = new pg.Client();
  await probe.connect();
  const { rows } = await probe.query(
    "SELECT count(*)::int AS n FROM pg_stat_activity WHERE backend_type = 'client backend' AND pid <> pg_backend_pid()");
  const max = await probe.query("SHOW max_connections");
  assert.equal(rows[0].n, 30); // 3 app servers × 10
  assert.equal(max.rows[0].max_connections, "100");
  await probe.end();
  await Promise.all(servers.map((p) => p.end()));
});
