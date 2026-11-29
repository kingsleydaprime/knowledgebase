// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { CountingDb, pageBatched, pageJoined, pageLazy } from "./repo.ts";

const raw = new pg.Client();
before(async () => { await raw.connect(); await raw.query(readFileSync(new URL("people.sql", import.meta.url), "utf8")); });
after(() => raw.end());

test("lazy loading: 50 orders cost 51 queries; 500 cost 501", async () => {
  for (const [limit, expected] of [[50, 51], [500, 501]]) {
    const db = new CountingDb(raw);
    const page = await pageLazy(db, limit);
    assert.equal(page.length, limit);
    assert.equal(db.queries, expected);
  }
});

test("the three ways return the same page", async () => {
  const lazy = await pageLazy(new CountingDb(raw), 50);
  assert.deepEqual(await pageJoined(new CountingDb(raw), 50), lazy);
  assert.deepEqual(await pageBatched(new CountingDb(raw), 50), lazy);
  assert.deepEqual(lazy[0], { id: 1, dish: "egusi", customer: "Customer 2" });
});

test("a join is 1 query and a batch is 2, whatever the page size", async () => {
  for (const limit of [50, 500]) {
    const j = new CountingDb(raw); await pageJoined(j, limit);
    const b = new CountingDb(raw); await pageBatched(b, limit);
    assert.deepEqual([j.queries, b.queries], [1, 2]);
  }
});

test("each query is a round trip: on a 1 ms network, 501 queries spend at least half a second just waiting", async () => {
  // Add 1 ms per query, a typical app-server-to-database round trip in one data centre.
  const slow = new CountingDb(raw);
  const send = slow.query.bind(slow);
  slow.query = async (sql, params) => { await new Promise((r) => setTimeout(r, 1)); return send(sql, params); };
  const t0 = performance.now(); await pageLazy(slow, 500); const lazyMs = performance.now() - t0;
  const fast = new CountingDb(raw);
  const sendF = fast.query.bind(fast);
  fast.query = async (sql, params) => { await new Promise((r) => setTimeout(r, 1)); return sendF(sql, params); };
  const t1 = performance.now(); await pageJoined(fast, 500); const joinMs = performance.now() - t1;
  assert.ok(lazyMs > 501 && joinMs < 100, `${lazyMs} ${joinMs}`);
  console.log(`500 orders: lazy ${Math.round(lazyMs)} ms, join ${Math.round(joinMs)} ms`);
});
