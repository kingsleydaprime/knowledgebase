// Run through ../shared/with-stores.sh, which starts a throwaway PostgreSQL and Redis.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { createClient } from "redis";
import { CachedMenu, Menu } from "./menu.ts";

const db = new pg.Pool({ max: 5 });
const r = createClient({ url: process.env.REDIS_URL });
before(async () => {
  await r.connect();
  await db.query(readFileSync(new URL("menu.sql", import.meta.url), "utf8"));
});
beforeEach(() => r.flushAll());
after(async () => { r.destroy(); await db.end(); });
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
async function timed(n: number, f: () => Promise<unknown>) {
  const t = performance.now();
  for (let i = 0; i < n; i++) await f();
  return (performance.now() - t) / n;               // average milliseconds a request
}

test("no cache: 200 requests, 200 queries, at least 50 ms each", async () => {
  const menu = new Menu(db);
  const ms = await timed(200, () => menu.load());
  assert.equal(menu.queries, 200);
  assert.ok(ms >= 50, `${ms} ms`);
});

test("cache-aside: 200 requests, 1 query, 199 hits, well under 5 ms each", async () => {
  const menu = new Menu(db);
  const cached = new CachedMenu(menu, r, 60);
  const ms = await timed(200, () => cached.get());
  assert.equal(menu.queries, 1);
  assert.deepEqual([cached.hits, cached.misses], [199, 1]);
  assert.ok(ms < 5, `${ms} ms`);
  const [first] = await cached.get();
  assert.deepEqual(first, { dish: "egusi", price_kobo: 300000, portions: 25 });
});

test("the copy expires: with a 1-second TTL, 25 requests over 2.5 seconds make 3 queries", async () => {
  const menu = new Menu(db);
  const cached = new CachedMenu(menu, r, 1);
  for (let i = 0; i < 25; i++) { await cached.get(); await sleep(100); }
  assert.ok(menu.queries >= 2 && menu.queries <= 4, `${menu.queries} queries`);
});

test("the copy is stale until it expires", async () => {
  const cached = new CachedMenu(new Menu(db), r, 60);
  await cached.get();
  await db.query("UPDATE dishes SET portions = 0 WHERE dish = 'egusi'");   // egusi has sold out
  const [egusi] = await cached.get();
  assert.equal(egusi.portions, 25, "the cache still says 25");
  await db.query("UPDATE dishes SET portions = 25 WHERE dish = 'egusi'");
});

test("Redis down: every request goes to the database, and none fails", async () => {
  const down = createClient({ url: "redis://127.0.0.1:1", socket: { reconnectStrategy: false } });
  down.on("error", () => {});
  const menu = new Menu(db);
  const cached = new CachedMenu(menu, down, 60);
  for (let i = 0; i < 5; i++) assert.equal((await cached.get()).length, 5);
  assert.equal(menu.queries, 5);
});
