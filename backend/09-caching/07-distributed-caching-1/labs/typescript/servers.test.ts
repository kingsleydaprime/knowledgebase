// Run through ../shared/with-stores.sh. Three ApiServer objects in one process stand in for three servers.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { createClient } from "redis";
import { ApiServer } from "./servers.ts";

const db = new pg.Pool({ max: 5 });
const r = createClient({ url: process.env.REDIS_URL });
const subscribers: ReturnType<typeof createClient>[] = [];
before(async () => { await r.connect(); await db.query(readFileSync(new URL("prices.sql", import.meta.url), "utf8")); });
beforeEach(async () => { await r.flushAll(); await db.query("UPDATE dishes SET price_kobo = 250000 WHERE dish = 'jollof'"); });
after(async () => { for (const s of subscribers) s.destroy(); r.destroy(); await db.end(); });
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
async function subscriber() {
  const s = r.duplicate();
  await s.connect();
  subscribers.push(s);
  return s;
}
// 300 requests for jollof's price, spread round-robin over the servers, as a load balancer would.
async function roundRobin(servers: ApiServer[], n = 300) {
  const seen: number[] = [];
  for (let i = 0; i < n; i++) seen.push(await servers[i % servers.length].price("jollof"));
  return seen;
}
const stale = (seen: number[]) => seen.filter((p) => p === 250000).length;

test("local caches only: after a change on server A, 2 in 3 requests still see the old price", async () => {
  const servers = [0, 1, 2].map(() => new ApiServer(db, r, { local: true, shared: false }));
  await roundRobin(servers, 3);
  await servers[0].setPrice("jollof", 300000);
  assert.equal(stale(await roundRobin(servers)), 200);
});

test("a shared Redis cache: after the change, no request sees the old price", async () => {
  const servers = [0, 1, 2].map(() => new ApiServer(db, r, { local: false, shared: true }));
  await roundRobin(servers, 3);
  await servers[0].setPrice("jollof", 300000);
  assert.equal(stale(await roundRobin(servers)), 0);
});

test("but every request is a trip to Redis: 3,000 requests, 3,000 GETs", async () => {
  const servers = [0, 1, 2].map(() => new ApiServer(db, r, { local: false, shared: true }));
  await roundRobin(servers, 3000);
  assert.equal(servers.reduce((s, x) => s + x.redisGets, 0), 3000);
});

test("two levels: local in front of Redis, 3,000 requests, 3 Redis GETs and 1 query", async () => {
  const servers = [0, 1, 2].map(() => new ApiServer(db, r, { local: true, shared: true }));
  await roundRobin(servers, 3000);
  assert.equal(servers.reduce((s, x) => s + x.redisGets, 0), 3);
  assert.equal(servers.reduce((s, x) => s + x.dbQueries, 0), 1);
});

test("two levels with pub/sub: a change clears every server's local copy", async () => {
  const servers = [0, 1, 2].map(() => new ApiServer(db, r, { local: true, shared: true }));
  for (const s of servers) await s.listen(await subscriber());
  await roundRobin(servers, 3);
  await servers[0].setPrice("jollof", 300000);
  await sleep(50);                                 // pub/sub delivery takes a moment
  assert.equal(stale(await roundRobin(servers)), 0);
});

test("a server that missed the message stays stale until its local TTL", async () => {
  const servers = [0, 1, 2].map(() => new ApiServer(db, r, { local: true, shared: true, localTtlMs: 500 }));
  const subs = [];
  for (const s of servers) { const sub = await subscriber(); subs.push(sub); await s.listen(sub); }
  await roundRobin(servers, 3);
  await subs[2].unsubscribe("invalidate");         // server C's connection dropped for a moment
  await servers[0].setPrice("jollof", 300000);
  await sleep(50);
  assert.equal(stale(await roundRobin(servers)), 100, "every request to C");
  await sleep(500);
  assert.equal(stale(await roundRobin(servers)), 0, "C's copy expired, and it read the new price");
});
