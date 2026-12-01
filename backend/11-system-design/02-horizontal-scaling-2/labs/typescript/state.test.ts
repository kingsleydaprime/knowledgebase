// Run through ../shared/with-stores.sh (it starts a throwaway Redis; the PostgreSQL it also starts isn't used).
import { test } from "node:test";
import assert from "node:assert/strict";
import { createClient } from "redis";
import { call, startFleet } from "./fleet.ts";
import { LIMIT } from "./cart.ts";

const report = (s: string) => console.log(`  # ${s}`);
const port = () => 20000 + Math.floor(Math.random() * 40000);
const DISHES = ["jollof", "egusi", "suya", "moi moi", "dodo", "zobo"];

async function fleet(kind: string) {
  const p = port();
  const f = await startFleet("./cart.ts", 3, [String(p), kind]);
  return { ...f, url: `http://127.0.0.1:${p}` };
}
// Add the 6 dishes to one cart, one request each, then read the cart 6 times.
async function shop(url: string, session: string) {
  for (const d of DISHES) await call("POST", `${url}/cart?session=${session}&dish=${encodeURIComponent(d)}`);
  const reads = [];
  for (let i = 0; i < 6; i++) reads.push((await call("GET", `${url}/cart?session=${session}`)).body);
  return reads as { pid: number; items: string[] }[];
}
async function orders(url: string, phone: string) {
  const window = String(Date.now());
  const answers = await Promise.all(Array.from({ length: 30 }, () =>
    call("POST", `${url}/order?phone=${phone}&window=${window}`)));
  return answers.filter((a) => a.status === 200).length;
}

test("a cart in each process's memory: each copy sees only the dishes that reached it", async () => {
  const f = await fleet("memory");
  try {
    const reads = await shop(f.url, "ada");
    report(`memory: reads saw ${reads.map((r) => `${r.items.length} (pid ${r.pid})`).join(", ")}`);
    assert.ok(reads.some((r) => r.items.length < DISHES.length));
  } finally { await f.stop(); }
});

test("a cart in Redis: every copy sees all 6, in order", async () => {
  const f = await fleet("redis");
  try {
    const reads = await shop(f.url, "bola");
    report(`redis: reads saw ${reads.map((r) => r.items.length).join(", ")} from ${new Set(reads.map((r) => r.pid)).size} processes`);
    for (const r of reads) assert.deepEqual(r.items, DISHES);
  } finally { await f.stop(); }
});

test("a rate limit in memory lets through up to 3 times the limit; in Redis, exactly the limit", async () => {
  const m = await fleet("memory");
  const inMemory = await orders(m.url, "08011111111").finally(m.stop);
  const r = await fleet("redis");
  const inRedis = await orders(r.url, "08022222222").finally(r.stop);
  report(`30 orders from one phone, limit ${LIMIT}: memory accepted ${inMemory}, redis accepted ${inRedis}`);
  assert.ok(inMemory > LIMIT && inMemory <= 3 * LIMIT, `${inMemory}`);
  assert.equal(inRedis, LIMIT);
});

test("a restart empties carts kept in memory, not carts kept in Redis", async () => {
  const before = await fleet("memory");
  await shop(before.url, "chidi");
  await before.stop();
  const after = await fleet("memory");
  const memory = (await call("GET", `${after.url}/cart?session=chidi`)).body.items.length;
  await after.stop();

  const r = createClient({ url: process.env.REDIS_URL });
  await r.connect();
  await r.del("cart:dayo");
  await r.quit();
  const rb = await fleet("redis");
  await shop(rb.url, "dayo");
  await rb.stop();
  const ra = await fleet("redis");
  const redis = (await call("GET", `${ra.url}/cart?session=dayo`)).body.items.length;
  await ra.stop();
  report(`after a restart: memory cart has ${memory}, redis cart has ${redis}`);
  assert.equal(memory, 0);
  assert.equal(redis, DISHES.length);
});
