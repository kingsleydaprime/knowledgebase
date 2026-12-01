// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { Crash, FakeBroker, placeOrderDualWrite, placeOrderWithOutbox, relay } from "./outbox.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("outbox.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
beforeEach(() => db.query(`DROP TABLE IF EXISTS outbox, orders; ${schema}`));
after(() => db.end());
const orders = async () => Number((await db.query("SELECT count(*) AS n FROM orders")).rows[0].n);
const heard = (b: FakeBroker) => new Set(b.published.map((p) => p.payload.order)).size;
async function drain(b: FakeBroker, crashAfterPublish?: (id: number) => boolean) {
  for (;;) {
    try { if ((await relay(db, b, { batch: 50, crashAfterPublish })) === 0) return; }
    catch (e) { if (!(e instanceof Crash)) throw e; }   // the relay "restarts" and carries on
  }
}

test("two steps, a crash between them on every 10th order: 10 orders nobody hears of", async () => {
  const b = new FakeBroker();
  for (let i = 1; i <= 100; i++) await placeOrderDualWrite(db, b, "08011111111", 3000, i % 10 === 0).catch((e) => { if (!(e instanceof Crash)) throw e; });
  report(`dual write: ${await orders()} orders saved, ${heard(b)} events published`);
  assert.equal(await orders(), 100);
  assert.equal(heard(b), 90);
});

test("two steps with the broker down: the order is saved, and its event is gone", async () => {
  const b = new FakeBroker();
  b.down = true;
  await assert.rejects(placeOrderDualWrite(db, b, "08022222222", 3000));
  b.down = false;
  report(`broker down, dual write: ${await orders()} order saved, ${b.published.length} events`);
  assert.equal(await orders(), 1);
  assert.equal(b.published.length, 0);
});

test("the outbox with the broker down: every order succeeds, and the relay publishes them all once it's back", async () => {
  const b = new FakeBroker();
  b.down = true;
  for (let i = 0; i < 20; i++) await placeOrderWithOutbox(db, "08033333333", 3000);
  await drain(b);
  const whileDown = b.published.length;
  b.down = false;
  await drain(b);
  report(`outbox, broker down: 20 orders placed, ${whileDown} published while down, ${heard(b)} after`);
  assert.equal(whileDown, 0);
  assert.equal(heard(b), 20);
});

test("the outbox with the relay crashing after every 10th publish: nothing lost, 10 published twice", async () => {
  const b = new FakeBroker();
  for (let i = 0; i < 100; i++) await placeOrderWithOutbox(db, "08044444444", 3000);
  const crashed = new Set<number>();
  await drain(b, (id) => id % 10 === 0 && !crashed.has(id) && crashed.add(id) !== undefined);
  report(`outbox, relay crashing: ${heard(b)} orders heard of, ${b.published.length} messages published`);
  assert.equal(heard(b), 100);
  assert.equal(b.published.length, 110);
});
