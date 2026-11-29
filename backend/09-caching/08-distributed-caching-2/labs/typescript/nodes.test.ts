// Run with NODES=4 through ../shared/with-stores.sh, which starts four throwaway Redis servers.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { createClient } from "redis";
import { SpreadCache, byModulo, byRing } from "./nodes.ts";

const urls = process.env.REDIS_URLS!.split(" ");
const NAMES = ["cache-1", "cache-2", "cache-3", "cache-4"];   // fixed names, so the ring is the same every run
const clients = new Map<string, ReturnType<typeof createClient>>();
before(async () => {
  for (const [i, name] of NAMES.entries()) {
    const c = createClient({ url: urls[i], socket: { reconnectStrategy: false } });
    c.on("error", () => {});
    await c.connect();
    clients.set(name, c);
  }
});
beforeEach(async () => { for (const c of clients.values()) if (c.isReady) await c.flushAll(); });
after(() => { for (const c of clients.values()) if (c.isOpen) c.destroy(); });

const KEYS = Array.from({ length: 10_000 }, (_, i) => `order:${i + 1}`);
const THREE = NAMES.slice(0, 3);
let loads = 0;                                                  // trips to the database
async function read(cache: SpreadCache, key: string) {
  const hit = await cache.get(key);
  if (hit) return hit;
  loads++;
  const value = `the order ${key}`;
  await cache.set(key, value);
  return value;
}
async function readAll(cache: SpreadCache) {
  loads = 0;
  for (let i = 0; i < KEYS.length; i += 1000) {             // 1,000 at a time: every key is different, so
    await Promise.all(KEYS.slice(i, i + 1000).map((k) => read(cache, k)));   // the counts are the same
  }
  return loads;
}
const perNode = (pick: (k: string) => string, nodes: string[]) => nodes.map((n) => KEYS.filter((k) => pick(k) === n).length);

test("10,000 keys over 3 nodes: modulo and the ring both spread them", () => {
  assert.deepEqual(perNode(byModulo(THREE), THREE), [3232, 3346, 3422]);
  assert.deepEqual(perNode(byRing(THREE), THREE), [3680, 2920, 3400]);
});

test("modulo, cache-3 removed: 6,672 misses, its own 3,422 and 3,250 more that moved", async () => {
  assert.equal(await readAll(new SpreadCache(clients, byModulo(THREE))), 10_000);   // cold: every key loads once
  assert.equal(await readAll(new SpreadCache(clients, byModulo(THREE))), 0);        // warm
  assert.equal(await readAll(new SpreadCache(clients, byModulo(NAMES.slice(0, 2)))), 6672);
});

test("the ring, cache-3 removed: 3,400 misses, only its own keys", async () => {
  await readAll(new SpreadCache(clients, byRing(THREE)));
  assert.equal(await readAll(new SpreadCache(clients, byRing(NAMES.slice(0, 2)))), 3400);
});

test("adding cache-4: modulo misses 7,546, the ring 2,487", async () => {
  await readAll(new SpreadCache(clients, byModulo(THREE)));
  assert.equal(await readAll(new SpreadCache(clients, byModulo(NAMES))), 7546);
  for (const c of clients.values()) await c.flushAll();
  await readAll(new SpreadCache(clients, byRing(THREE)));
  const ring = new SpreadCache(clients, byRing(NAMES));
  assert.equal(await readAll(ring), 2487);
});

test("a hot key: 3,000 reads of the menu all land on one node; three copies spread them", async () => {
  const cache = new SpreadCache(clients, byRing(THREE));
  for (let i = 0; i < 3000; i++) await read(cache, "menu");          // one at a time: the same key
  assert.deepEqual([...cache.gets.entries()], [["cache-1", 3000]]);
  const copies = new SpreadCache(clients, byRing(THREE));
  for (let i = 0; i < 3000; i++) await read(copies, `menu#${i % 3}`);
  assert.deepEqual(THREE.map((n) => copies.gets.get(n) ?? 0), [1000, 1000, 1000]);
});

test("a node that dies without being removed: its keys miss, and no request fails", async () => {
  const cache = new SpreadCache(clients, byModulo(THREE));
  await readAll(cache);
  await clients.get("cache-3")!.sendCommand(["SHUTDOWN", "NOSAVE"]).catch(() => {});
  assert.equal(await readAll(cache), 3422);
});
