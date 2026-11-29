// Run through ../shared/with-stores.sh, which starts a throwaway PostgreSQL and Redis.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { createClient } from "redis";
import { PriceCache, VersionedPriceCache } from "./invalidate.ts";

const db = new pg.Pool({ max: 5 });
const r = createClient({ url: process.env.REDIS_URL });
before(() => r.connect());
beforeEach(async () => {
  await r.flushAll();
  await db.query("DROP TABLE IF EXISTS dishes");
  await db.query(readFileSync(new URL("prices.sql", import.meta.url), "utf8"));
});
after(async () => { r.destroy(); await db.end(); });
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
const inDb = async () => (await db.query("SELECT price_kobo FROM dishes WHERE dish = 'jollof'")).rows[0].price_kobo;

// The race, stepped: reader misses and reads 250000; the writer changes it to 300000 and deletes the copy;
// then the reader, late, fills the cache with what it read.
async function race(cache: PriceCache, write: () => Promise<unknown>) {
  await cache.read("jollof", write);
}

test("no race: a write deletes the copy, and the next read loads the new price", async () => {
  const cache = new PriceCache(db, r, 3600);
  assert.equal(await cache.read("jollof"), 250000);
  await cache.write("jollof", 300000);
  assert.equal(await cache.read("jollof"), 300000);
});

test("the race: the cache keeps the old price after the write, for the whole TTL", async () => {
  const cache = new PriceCache(db, r, 3600);
  await race(cache, () => cache.write("jollof", 300000));
  assert.equal(await inDb(), 300000);
  assert.equal(await cache.read("jollof"), 250000, "stale");
  assert.ok((await r.ttl("price:jollof")) > 3500, "and it will stay stale for an hour");
});

test("a short TTL bounds it: with 1 second, the stale copy is gone a second later", async () => {
  const cache = new PriceCache(db, r, 1);
  await race(cache, () => cache.write("jollof", 300000));
  assert.equal(await cache.read("jollof"), 250000);
  await sleep(1100);
  assert.equal(await cache.read("jollof"), 300000);
});

test("delete again a moment later: the stale copy the reader put back is cleared", async () => {
  const cache = new PriceCache(db, r, 3600);
  let second!: Promise<unknown>;
  await race(cache, async () => { second = cache.writeAndDeleteAgain("jollof", 300000, 200); await sleep(50); });
  assert.equal(await cache.read("jollof"), 250000, "stale for now");
  await second;
  assert.equal(await cache.read("jollof"), 300000);
});

test("versions: the reader's older copy is refused, and the cache never goes stale", async () => {
  const cache = new VersionedPriceCache(db, r, 3600);
  await race(cache, () => cache.write("jollof", 300000));
  assert.equal(await cache.read("jollof"), 300000);
  assert.deepEqual(JSON.parse((await r.get("price:jollof"))!), { price_kobo: 300000, version: 2 });
});
