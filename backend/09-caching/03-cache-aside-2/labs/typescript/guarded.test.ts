// Run through ../shared/with-stores.sh. menu.ts and menu.sql are lesson 02's, copied here.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { createClient } from "redis";
import { CachedMenu, Menu } from "./menu.ts";
import { GuardedMenu, OrderLookup, withJitter } from "./guarded.ts";

const db = new pg.Pool({ max: 20 });
const r = createClient({ url: process.env.REDIS_URL });
const file = (f: string) => readFileSync(new URL(f, import.meta.url), "utf8");
before(async () => { await r.connect(); await db.query(file("menu.sql")); await db.query(file("orders.sql")); });
beforeEach(() => r.flushAll());
after(async () => { r.destroy(); await db.end(); });
const many = (n: number, f: () => Promise<unknown>) => Promise.all(Array.from({ length: n }, f));

test("the stampede: 100 requests arrive while the menu isn't cached, and all 100 query", async () => {
  const menu = new Menu(db);
  await many(100, () => new CachedMenu(menu, r, 60).get());
  assert.equal(menu.queries, 100);
});

test("with a lock: the same 100 requests make 1 query, and all get the menu", async () => {
  const menu = new Menu(db);
  const results = await many(100, () => new GuardedMenu(menu, r, 60).get());
  assert.equal(menu.queries, 1);
  assert.ok(results.every((m: any) => m.length === 5));
  assert.equal(await r.exists("menu:lock"), 0, "the lock is gone");
});

test("missing orders: 1,000 lookups of an id that doesn't exist make 1,000 queries", async () => {
  const lookup = new OrderLookup(db, r, false);
  for (let i = 0; i < 1000; i++) assert.equal(await lookup.get(999_999), null);
  assert.equal(lookup.queries, 1000);
});

test("remembering 'none': the same 1,000 lookups make 1 query", async () => {
  const lookup = new OrderLookup(db, r, true);
  for (let i = 0; i < 1000; i++) assert.equal(await lookup.get(999_999), null);
  assert.equal(lookup.queries, 1);
  assert.equal(await r.get("order:999999"), "none");
  assert.deepEqual(await lookup.get(42), { id: "42", phone: "08000000042", dish: "jollof" });
});

test("1,000 keys cached in the same moment: all expire in the same second, or spread over about 13", async () => {
  for (let i = 0; i < 1000; i++) await r.set(`dish:${i}`, "x", { expiration: { type: "EX", value: 60 } });
  const plain = new Set(await Promise.all(Array.from({ length: 1000 }, (_, i) => r.ttl(`dish:${i}`))));
  assert.ok(plain.size <= 2, `${plain.size}`); // 60 everywhere, or 59 if the loop crossed a second
  await r.flushAll();
  for (let i = 0; i < 1000; i++) await r.set(`dish:${i}`, "x", { expiration: { type: "EX", value: withJitter(60) } });
  const ttls = await Promise.all(Array.from({ length: 1000 }, (_, i) => r.ttl(`dish:${i}`)));
  const perSecond = new Map<number, number>();
  for (const t of ttls) perSecond.set(t, (perSecond.get(t) ?? 0) + 1);
  assert.ok(perSecond.size >= 12 && perSecond.size <= 14, `${perSecond.size} different seconds`);
  assert.ok(Math.max(...perSecond.values()) < 150, "no second has more than about a seventh of them");
  assert.ok(Math.min(...ttls) >= 53 && Math.max(...ttls) <= 66);
});
