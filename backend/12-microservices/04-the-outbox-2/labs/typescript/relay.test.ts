// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { addEvent, cleanup, FakeBroker, leaderRelay, listeningRelay, relayOnce } from "./relay.ts";

const db = new pg.Pool({ max: 20 });
const schema = readFileSync(new URL("relay.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
beforeEach(() => db.query(`DROP TABLE IF EXISTS outbox, orders; DROP FUNCTION IF EXISTS outbox_notify; ${schema}`));
after(() => db.end());

// 50 orders, each with "placed" then "paid", in that order in the outbox.
async function fill() {
  for (let o = 1; o <= 50; o++) for (const type of ["placed", "paid"]) await addEvent(db, { order: o, type });
}
async function run(relays: number, lock: "none" | "skip") {
  const b = new FakeBroker();
  await Promise.all(Array.from({ length: relays }, async () => {
    while ((await relayOnce(db, b, { batch: 5, lock })) > 0);
  }));
  return b;
}
// How many orders had "paid" published before "placed".
const outOfOrder = (b: FakeBroker) => {
  const first = new Map<number, string>();
  for (const p of b.published) if (!first.has(p.payload.order)) first.set(p.payload.order, p.payload.type);
  return [...first.values()].filter((t) => t === "paid").length;
};

test("two relays with no locking publish rows twice; with SKIP LOCKED, each row once", async () => {
  await fill();
  const none = await run(2, "none");
  await db.query("UPDATE outbox SET sent_at = NULL");
  const skip = await run(2, "skip");
  report(`100 rows, 2 relays: no locking published ${none.published.length}, SKIP LOCKED ${skip.published.length} (${outOfOrder(skip)} orders had "paid" before "placed")`);
  assert.ok(none.published.length > 100, `${none.published.length}`);
  assert.equal(skip.published.length, 100);
  assert.equal(new Set(skip.published.map((p) => p.id)).size, 100);
});

test("a leader holding an advisory lock publishes everything in order; when it dies, another takes over", async () => {
  await fill();
  const b = new FakeBroker();
  const a = await leaderRelay(b, db), c = await leaderRelay(b, db);
  const first = await a.tryOnce();
  const second = await c.tryOnce();
  await a.die();
  for (let o = 51; o <= 60; o++) await addEvent(db, { order: o, type: "placed" });
  const takeover = await c.tryOnce();
  await c.die();
  report(`leader published ${first}, the other got ${second} (not leader); after the leader died the other published ${takeover}; out of order: ${outOfOrder(b)}`);
  assert.equal(first, 100);
  assert.equal(second, -1);
  assert.equal(takeover, 10);
  assert.equal(outOfOrder(b), 0);
});

test("polling every second against LISTEN/NOTIFY: time from commit to publish", async () => {
  const b = new FakeBroker();
  const relay = await listeningRelay(db, b, 1000);
  const lags: number[] = [];
  for (let i = 0; i < 10; i++) {
    const t = performance.now();
    await addEvent(db, { order: i, type: "placed" });
    while (b.published.length < i + 1) await sleep(1);
    lags.push(performance.now() - t);
    await sleep(Math.random() * 100);
  }
  await relay.stop();
  const avg = lags.reduce((a, x) => a + x, 0) / lags.length;
  report(`with NOTIFY: average ${avg.toFixed(1)} ms from commit to publish (polling every 1,000 ms would average about 500)`);
  assert.ok(avg < 50, `${avg}`);
});

test("cleanup deletes sent rows past their age, and never an unsent one", async () => {
  await fill();
  await run(1, "skip");
  for (let o = 1; o <= 5; o++) await addEvent(db, { order: 100 + o, type: "placed" });
  await db.query("UPDATE outbox SET sent_at = sent_at - interval '8 days' WHERE sent_at IS NOT NULL");
  const deleted = await cleanup(db, "7 days");
  const left = Number((await db.query("SELECT count(*) AS n FROM outbox")).rows[0].n);
  report(`cleanup: deleted ${deleted} sent rows, ${left} unsent left`);
  assert.equal(deleted, 100);
  assert.equal(left, 5);
});
