// Run through ../shared/with-stores.sh, which starts a throwaway PostgreSQL and Redis.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { createClient } from "redis";
import { TaggedPages, VersionedPages, deleteMatching } from "./pages.ts";

const db = new pg.Pool({ max: 5 });
const r = createClient({ url: process.env.REDIS_URL });
const AREAS = ["Yaba", "Ikeja", "Lekki", "Surulere", "Ajah", "Ikoyi", "Maryland", "Gbagada", "Festac", "Oshodi"];
before(async () => { await r.connect(); await db.query(readFileSync(new URL("shop.sql", import.meta.url), "utf8")); });
beforeEach(async () => { await r.flushAll(); await db.query("UPDATE dishes SET price_kobo = 250000 WHERE dish = 'jollof'"); });
after(async () => { r.destroy(); await db.end(); });
const jollof = (page: any) => page.dishes.find((d: any) => d.dish === "jollof").price_kobo;

test("10 area pages, each showing jollof: change jollof and all 10 are wrong", async () => {
  const pages = new TaggedPages(db, r);
  for (const a of AREAS) await pages.get(a);
  await db.query("UPDATE dishes SET price_kobo = 300000 WHERE dish = 'jollof'");
  for (const a of AREAS) assert.equal(jollof(await pages.get(a)), 250000);
  assert.equal(pages.builds, 10);
});

test("tags: invalidating jollof deletes exactly its 10 pages", async () => {
  const pages = new TaggedPages(db, r);
  for (const a of AREAS) await pages.get(a);
  await r.set("unrelated", "kept");
  await db.query("UPDATE dishes SET price_kobo = 300000 WHERE dish = 'jollof'");
  assert.equal(await pages.invalidateDish("jollof"), 10);
  for (const a of AREAS) assert.equal(jollof(await pages.get(a)), 300000);
  assert.equal(pages.builds, 20);
  assert.equal(await r.get("unrelated"), "kept");
  assert.equal(await r.sCard("tag:dish:jollof"), 10, "the rebuilt pages tagged themselves again");
});

test("versions: one INCR makes every page miss; the 10 old keys stay until their TTL", async () => {
  const pages = new VersionedPages(db, r);
  for (const a of AREAS) await pages.get(a);
  await db.query("UPDATE dishes SET price_kobo = 300000 WHERE dish = 'jollof'");
  await pages.invalidateMenu();
  for (const a of AREAS) assert.equal(jollof(await pages.get(a)), 300000);
  assert.equal(pages.builds, 20);
  assert.equal(await r.get("menu:version"), "2");
  assert.equal((await r.keys("page:v1:*")).length, 10, "unreachable, but still taking memory");
});

test("SCAN by pattern: finding 10 page keys among 100,000 others takes about 1,000 round trips", async () => {
  const pages = new TaggedPages(db, r);
  for (const a of AREAS) await pages.get(a);
  for (let i = 0; i < 100_000; i += 1000) {
    const tx = r.multi();
    for (let k = i; k < i + 1000; k++) tx.set(`session:${k}`, "x");
    await tx.exec();
  }
  const { calls, deleted } = await deleteMatching(r, "page:*");
  assert.equal(deleted, 10);
  assert.ok(calls > 900 && calls < 1200, `${calls} SCAN calls`);
});
