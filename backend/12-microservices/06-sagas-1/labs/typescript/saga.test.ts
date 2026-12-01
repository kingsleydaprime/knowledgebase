// Run through ../shared/with-postgres.sh. Orders, payments and the kitchen each have their own database.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { freshDatabases } from "./dbs.ts";
import { placeOrderSaga, runSaga, type Dbs } from "./saga.ts";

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

const one = async (p: { query: Function }, sql: string, args: unknown[] = []) => (await (p as any).query(sql, args)).rows[0];
const world = async (id: number, phone: string, dish: string) => ({
  order: (await one(db.orders, "SELECT status FROM orders WHERE id = $1", [id]))?.status ?? null,
  wallet: (await one(db.payments, "SELECT balance_kobo FROM wallets WHERE phone = $1", [phone])).balance_kobo,
  portions: (await one(db.kitchen, "SELECT portions FROM stock WHERE dish = $1", [dish])).portions,
});

test("every step succeeds: the order is confirmed, paid for and its portions reserved", async () => {
  const r = await runSaga(placeOrderSaga(db, { id: 1, phone: "08011111111", dish: "jollof", portions: 2, totalKobo: 3000 }));
  const w = await world(1, "08011111111", "jollof");
  report(`happy path: ${r.log.join(" → ")}; ${JSON.stringify(w)}`);
  assert.ok(r.ok);
  assert.deepEqual(w, { order: "confirmed", wallet: 7000, portions: 3 });
});

test("the payment is declined: the order is cancelled, and nothing else changed", async () => {
  const r = await runSaga(placeOrderSaga(db, { id: 2, phone: "08022222222", dish: "jollof", portions: 2, totalKobo: 3000 }));
  const w = await world(2, "08022222222", "jollof");
  report(`declined: ${r.log.join(" → ")}; ${JSON.stringify(w)}`);
  assert.deepEqual(r.log, ["create order done", "take payment failed: payment declined", "create order undone"]);
  assert.deepEqual(w, { order: "cancelled", wallet: 1000, portions: 5 });
});

test("the dish is sold out after payment: the payment is refunded and the order cancelled", async () => {
  const r = await runSaga(placeOrderSaga(db, { id: 3, phone: "08011111111", dish: "egusi", portions: 1, totalKobo: 2000 }));
  const w = await world(3, "08011111111", "egusi");
  const pay = await one(db.payments, "SELECT status FROM payments WHERE order_id = 3");
  report(`sold out: ${r.log.join(" → ")}; ${JSON.stringify(w)}; payment ${pay.status}`);
  assert.deepEqual(r.log, ["create order done", "take payment done", "reserve portions failed: egusi sold out",
                           "take payment undone", "create order undone"]);
  assert.deepEqual(w, { order: "cancelled", wallet: 10000, portions: 0 });
  assert.equal(pay.status, "refunded");
});

test("halfway through, everyone can see the order pending and the money taken", async () => {
  let halfway: unknown;
  await runSaga(placeOrderSaga(db, { id: 4, phone: "08011111111", dish: "jollof", portions: 1, totalKobo: 1500 }),
    async (step) => { if (step === "take payment") halfway = await world(4, "08011111111", "jollof"); });
  report(`after "take payment": ${JSON.stringify(halfway)}`);
  assert.deepEqual(halfway, { order: "pending", wallet: 8500, portions: 5 });
});
