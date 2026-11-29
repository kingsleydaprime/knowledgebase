// Run through ../shared/with-stores.sh, which starts a throwaway PostgreSQL and Redis and sets REDIS_URL.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { addView, addViewByHand, connect, type Redis, saveDish, sellPortion, setSpecial } from "./keys.ts";

let r: Redis;
before(async () => { r = await connect(); });
beforeEach(async () => { await r.flushAll(); await r.configSet({ maxmemory: "0", "maxmemory-policy": "noeviction" }); });
after(() => r.destroy());
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

test("a key with an expiry is there, then it isn't", async () => {
  await setSpecial(r, "ofada", 1);
  assert.equal(await r.get("special"), "ofada");
  assert.ok((await r.ttl("special")) <= 1);
  await sleep(1100);
  assert.equal(await r.get("special"), null);
});

test("100 views at once: by hand counts 1, INCR counts 100", async () => {
  await Promise.all(Array.from({ length: 100 }, () => addViewByHand(r, "jollof")));
  assert.equal(await r.get("views:jollof"), "1");
  await Promise.all(Array.from({ length: 100 }, () => addView(r, "suya")));
  assert.equal(await r.get("views:suya"), "100");
});

test("a hash: fields under one key, changed one at a time", async () => {
  await saveDish(r, "jollof", 250000, 40);
  assert.deepEqual(await r.hGetAll("dish:jollof"), { price_kobo: "250000", portions: "40" });
  assert.equal(await sellPortion(r, "jollof"), 39);
  assert.equal(await r.hGet("dish:jollof", "price_kobo"), "250000");
});

test("memory: the jollof hash takes 72 bytes, a small counter 32", async () => {
  await saveDish(r, "jollof", 250000, 40);
  await addView(r, "suya");
  assert.equal(await r.memoryUsage("dish:jollof"), 72);
  assert.equal(await r.memoryUsage("views:suya"), 32);
});

async function fill(n: number) {
  let refused = 0, message = "";
  const value = "x".repeat(100);
  for (let i = 0; i < n; i++) {
    try { await r.set(`k:${i}`, value); } catch (e: any) { refused++; message = e.message; }
  }
  return { refused, message };
}

test("full, with noeviction: writes are refused", async () => {
  await r.configSet({ maxmemory: "2mb", "maxmemory-policy": "noeviction" });
  const { refused, message } = await fill(20_000);
  const kept = await r.dbSize();
  assert.ok(kept > 5000 && kept < 6500, `kept ${kept}`);
  assert.equal(kept + refused, 20_000);
  assert.match(message, /OOM command not allowed/);
});

test("full, with allkeys-lru: the least recently used keys are thrown out", async () => {
  await r.configSet({ maxmemory: "2mb", "maxmemory-policy": "allkeys-lru" });
  await r.configResetStat();
  const { refused } = await fill(20_000);
  assert.equal(refused, 0);
  const kept = await r.dbSize();
  const evicted = Number((await r.info("stats")).match(/evicted_keys:(\d+)/)![1]);
  assert.ok(kept > 6500 && kept < 8000, `kept ${kept}`);
  assert.ok(evicted >= 20_000 - kept, `evicted ${evicted}`); // every key that isn't there was evicted
  assert.equal(await r.exists("k:0"), 0, "the first key written is long gone");
});
