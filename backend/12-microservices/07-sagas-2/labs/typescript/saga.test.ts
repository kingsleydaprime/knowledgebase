// Run through ../shared/with-postgres.sh. Orders, payments and the kitchen each have their own database.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { freshDatabases } from "./dbs.ts";
import { advance, Crash, resumeStuck, startSaga, steps, type Dbs } from "./saga.ts";

const [ordersSql, paymentsSql, kitchenSql] = readFileSync(new URL("saga.sql", import.meta.url), "utf8").split(/-- @\w+/);
const report = (s: string) => console.log(`  # ${s}`);
let db: Dbs;
beforeEach(async () => {
  if (db) for (const p of Object.values(db)) await p.end();
  db = (await freshDatabases("orders", "payments", "kitchen")) as Dbs;
  await db.orders.query(ordersSql);
  await db.payments.query(paymentsSql);
  await db.kitchen.query(kitchenSql);
});
after(async () => { for (const p of Object.values(db)) await p.end(); });

const wallet = async () => (await db.payments.query("SELECT balance_kobo FROM wallets")).rows[0].balance_kobo;
const sagaRow = async (id: number) => (await db.orders.query("SELECT step, direction, status FROM sagas WHERE id = $1", [id])).rows[0];
const order = (id: number, dish = "jollof") => ({ id, phone: "08011111111", dish, portions: 2, totalKobo: 3000 });
async function crashThenResume(id: number, dish: string, crashAfter: string, idempotent: boolean) {
  const s = steps(db, { idempotent });
  await startSaga(db, order(id, dish));
  await assert.rejects(advance(db, id, s, crashAfter), Crash);
  const stuck = await sagaRow(id);
  const resumed = await resumeStuck(db, s, "0 seconds");
  return { stuck, resumed, final: await sagaRow(id) };
}

test("a crash right after taking payment: the saga resumes, and an idempotent payment charges once", async () => {
  const r = await crashThenResume(1, "jollof", "take payment", true);
  report(`crashed at ${JSON.stringify(r.stuck)}; resumed ${r.resumed}; now ${r.final.status}; wallet ${await wallet()}`);
  assert.equal(r.stuck.step, 1);                 // its record still says "take payment is next"
  assert.equal(r.final.status, "done");
  assert.equal(await wallet(), 7000);
});

test("the same crash with Sagas 1's payment step charges twice", async () => {
  const r = await crashThenResume(2, "jollof", "take payment", false);
  report(`not idempotent: now ${r.final.status}; wallet ${await wallet()}`);
  assert.equal(r.final.status, "done");
  assert.equal(await wallet(), 4000);
});

test("a crash right after a refund: resuming refunds once, and the saga ends undone", async () => {
  const r = await crashThenResume(3, "egusi", "undo take payment", true);
  const pay = (await db.payments.query("SELECT status FROM payments WHERE order_id = 3")).rows[0].status;
  const o = (await db.orders.query("SELECT status FROM orders WHERE id = 3")).rows[0].status;
  report(`crashed while compensating at ${JSON.stringify(r.stuck)}; now ${r.final.status}; wallet ${await wallet()}, payment ${pay}, order ${o}`);
  assert.equal(r.stuck.direction, "back");
  assert.equal(r.final.status, "undone");
  assert.equal(await wallet(), 10000);
  assert.equal(pay, "refunded");
  assert.equal(o, "cancelled");
});

test("resuming only picks up sagas that have stopped moving", async () => {
  const s = steps(db, { idempotent: true });
  await startSaga(db, order(4));
  await assert.rejects(advance(db, 4, s, "create order"), Crash);
  const tooSoon = await resumeStuck(db, s, "1 minute");
  await db.orders.query("UPDATE sagas SET updated_at = now() - interval '2 minutes' WHERE id = 4");
  const later = await resumeStuck(db, s, "1 minute");
  report(`stuck saga picked up: ${tooSoon} straight away, ${later} once it was 2 minutes old`);
  assert.equal(tooSoon, 0);
  assert.equal(later, 1);
  assert.equal((await sagaRow(4)).status, "done");
});
