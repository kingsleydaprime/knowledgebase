// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { deliver, placeOrderWithCalls, placeOrderWithEvent, service } from "./eda.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("eda.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
beforeEach(() => db.query(`DROP TABLE IF EXISTS deliveries, events, orders; ${schema}`));
after(() => db.end());
const timed = async (f: () => Promise<unknown>) => { const t = performance.now(); await f(); return performance.now() - t; };
const three = () => [service("kitchen", 30), service("sms", 50), service("loyalty", 40)];
const orders = async () => Number((await db.query("SELECT count(*) AS n FROM orders")).rows[0].n);

test("calls: each order waits for all three services, about 120 ms", async () => {
  const s = three();
  const ms = await timed(() => placeOrderWithCalls(db, "08011111111", s));
  report(`one order with calls: ${ms.toFixed(0)} ms`);
  assert.ok(ms >= 120, `${ms}`);
});

test("calls with loyalty down: every order errors, though it was saved, cooked and texted", async () => {
  const [kitchen, sms, loyalty] = three();
  loyalty.down = true;
  let errors = 0;
  for (let i = 0; i < 10; i++) await placeOrderWithCalls(db, "08022222222", [kitchen, sms, loyalty]).catch(() => errors++);
  report(`loyalty down, calls: ${errors} of 10 errored; saved ${await orders()}, kitchen ${kitchen.handled.length}, sms ${sms.handled.length}, loyalty ${loyalty.handled.length}`);
  assert.equal(errors, 10);
  assert.equal(await orders(), 10);
  assert.equal(kitchen.handled.length, 10);
  assert.equal(sms.handled.length, 10);
  assert.equal(loyalty.handled.length, 0);
});

test("an event: the order answers in a few ms, and each service catches up on its own", async () => {
  const ms = await timed(() => placeOrderWithEvent(db, "08033333333"));
  report(`one order with an event: ${ms.toFixed(1)} ms`);
  assert.ok(ms < 30, `${ms}`);
});

test("an event with loyalty down: every order succeeds; loyalty catches up when it's back", async () => {
  const [kitchen, sms, loyalty] = three();
  loyalty.down = true;
  for (let i = 0; i < 10; i++) await placeOrderWithEvent(db, "08044444444");
  for (const s of [kitchen, sms, loyalty]) await deliver(db, s);
  const whileDown = loyalty.handled.length;
  loyalty.down = false;
  await deliver(db, loyalty);
  report(`loyalty down, events: 10 placed; kitchen ${kitchen.handled.length}, sms ${sms.handled.length}, loyalty ${whileDown} while down and ${loyalty.handled.length} after`);
  assert.equal(await orders(), 10);
  assert.equal(kitchen.handled.length, 10);
  assert.equal(sms.handled.length, 10);
  assert.equal(whileDown, 0);
  assert.deepEqual(loyalty.handled, kitchen.handled);
});

test("a new subscriber gets every past event, and the order code doesn't change", async () => {
  for (let i = 0; i < 20; i++) await placeOrderWithEvent(db, "08055555555");
  const analytics = service("analytics", 0);
  const n = await deliver(db, analytics);
  report(`new analytics subscriber handled ${n} past events`);
  assert.equal(n, 20);
});
