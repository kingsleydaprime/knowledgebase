// Run through ../shared/with-stores.sh, which starts a throwaway PostgreSQL and Redis.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { createClient } from "redis";
import { Prices, ViewCounter } from "./writes.ts";

const db = new pg.Pool({ max: 5 });
const r = createClient({ url: process.env.REDIS_URL });
before(() => r.connect());
beforeEach(async () => {
  await r.flushAll();
  await db.query("DROP TABLE IF EXISTS dish_views, dishes");
  await db.query(readFileSync(new URL("menu.sql", import.meta.url), "utf8"));
});
after(async () => { r.destroy(); await db.end(); });
const DISHES = ["jollof", "egusi", "suya", "moi moi", "fried rice"];
const views = async () => Object.fromEntries((await db.query("SELECT dish, views::int AS n FROM dish_views")).rows.map((x) => [x.dish, x.n]));

async function day(prices: Prices, write: "setAndDelete" | "setThrough") {
  // 100 price changes, each followed by 10 reads of that dish.
  for (let i = 0; i < 100; i++) {
    const dish = DISHES[i % 5];
    await prices[write](dish, 200000 + i * 100);
    for (let k = 0; k < 10; k++) assert.equal(await prices.get(dish), 200000 + i * 100);
  }
}

test("delete on write: 100 changes, 1,000 reads, 100 queries (one miss after each change)", async () => {
  const prices = new Prices(db, r);
  await day(prices, "setAndDelete");
  assert.equal(prices.queries, 100);
});

test("write-through: the same day makes no read queries at all", async () => {
  const prices = new Prices(db, r);
  await day(prices, "setThrough");
  assert.equal(prices.queries, 0);
});

test("write-behind: 10,000 views flushed every 1,000 are 10 database writes", async () => {
  const counter = new ViewCounter(db, r);
  for (let i = 0; i < 10_000; i++) {
    await counter.record(DISHES[i % 5]);
    if ((i + 1) % 1000 === 0) assert.equal(await counter.flush(), 5);
  }
  assert.equal(counter.writes, 10);
  assert.deepEqual(await views(), { jollof: 2000, egusi: 2000, suya: 2000, "moi moi": 2000, "fried rice": 2000 });
});

test("write-behind: Redis loses its memory before a flush, and those views are gone", async () => {
  const counter = new ViewCounter(db, r);
  for (let i = 0; i < 1500; i++) await counter.record(DISHES[i % 5]);
  await counter.flush();                                   // 1,500 are safe in the database
  for (let i = 0; i < 700; i++) await counter.record("jollof");
  await r.flushAll();                                      // stands in for a Redis restart with no persistence
  await counter.flush();
  assert.equal((await views()).jollof, 300, "the 700 jollof views after the flush never reached the database");
});

test("a write-through that fails halfway: the database changed, the cache didn't", async () => {
  const prices = new Prices(db, r);
  await prices.get("jollof");                               // cached at 250000
  const broken = createClient({ url: "redis://127.0.0.1:1", socket: { reconnectStrategy: false } });
  broken.on("error", () => {});
  await assert.rejects(new Prices(db, broken).setThrough("jollof", 300000));
  assert.equal((await db.query("SELECT price_kobo FROM dishes WHERE dish = 'jollof'")).rows[0].price_kobo, 300000);
  assert.equal(await prices.get("jollof"), 250000, "readers still see the old price until the copy expires");
});
