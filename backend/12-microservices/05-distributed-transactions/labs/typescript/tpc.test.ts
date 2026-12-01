// Run through ../shared/with-postgres.sh, which turns on max_prepared_transactions.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import type pg from "pg";
import { freshDatabases } from "./dbs.ts";
import { inDoubt, placeAndPay, placeAndPayTwoCommits } from "./tpc.ts";

const [ordersSql, paymentsSql] = readFileSync(new URL("tpc.sql", import.meta.url), "utf8").split("-- @payments");
const report = (s: string) => console.log(`  # ${s}`);
let orders: pg.Pool, payments: pg.Pool;
beforeEach(async () => {
  if (orders) { await orders.end(); await payments.end(); }
  ({ orders, payments } = await freshDatabases("orders", "payments"));
  await orders.query(ordersSql);
  await payments.query(paymentsSql);
});
after(async () => {
  for (const db of [orders, payments]) for (const gid of await inDoubt(db)) await db.query(`ROLLBACK PREPARED '${gid}'`);
  await orders.end(); await payments.end();
});
const balance = async (p: string) => (await payments.query("SELECT balance_kobo FROM wallets WHERE phone = $1", [p])).rows[0].balance_kobo;
const orderCount = async () => Number((await orders.query("SELECT count(*) AS n FROM orders")).rows[0].n);

test("both databases commit, or neither: a wallet too small rolls back the order too", async () => {
  assert.equal(await placeAndPay(orders, payments, { id: 1, phone: "08011111111", totalKobo: 3000 }), "committed");
  await assert.rejects(placeAndPay(orders, payments, { id: 2, phone: "08022222222", totalKobo: 3000 }));
  report(`ok order: wallet ${await balance("08011111111")}; too-small wallet: orders ${await orderCount()}, wallet ${await balance("08022222222")}`);
  assert.equal(await balance("08011111111"), 7000);
  assert.equal(await orderCount(), 1);
  assert.equal(await balance("08022222222"), 1000);
});

test("the coordinator dies between the phases: both transactions wait in doubt, holding their locks", async () => {
  await placeAndPay(orders, payments, { id: 3, phone: "08011111111", totalKobo: 2000 }, { crashAfterPrepare: true });
  const doubt = [...await inDoubt(orders), ...await inDoubt(payments)];
  const visible = await orderCount();
  const c = await payments.connect();
  await c.query("SET lock_timeout = '500ms'");
  const t = performance.now();
  const blocked = await c.query("UPDATE wallets SET balance_kobo = balance_kobo + 500 WHERE phone = '08011111111'")
    .then(() => false, (e) => /lock timeout/.test(e.message));
  const waited = Math.round(performance.now() - t);
  c.release();
  report(`in doubt: ${doubt.join(", ")}; order visible: ${visible}; a top-up to the same wallet ${blocked ? `blocked for ${waited} ms` : "went through"}`);
  assert.deepEqual(doubt, ["order-3-orders", "order-3-payments"]);
  assert.equal(visible, 0);
  assert.ok(blocked);

  // Someone has to decide. Both promised to commit, so the right answer is to commit both.
  await orders.query("COMMIT PREPARED 'order-3-orders'");
  await payments.query("COMMIT PREPARED 'order-3-payments'");
  assert.equal(await orderCount(), 1);
  assert.equal(await balance("08011111111"), 8000);
});

test("two-phase commit costs extra round trips on every order", async () => {
  const time = async (f: (i: number) => Promise<unknown>) => {
    const t = performance.now();
    for (let i = 0; i < 100; i++) await f(i);
    return (performance.now() - t) / 100;
  };
  const twoPc = await time((i) => placeAndPay(orders, payments, { id: 100 + i, phone: "08011111111", totalKobo: 10 }));
  const plain = await time((i) => placeAndPayTwoCommits(orders, payments, { id: 1000 + i, phone: "08011111111", totalKobo: 10 }));
  report(`per order: two-phase commit ${twoPc.toFixed(2)} ms, two plain commits ${plain.toFixed(2)} ms`);
  assert.ok(twoPc > plain, `${twoPc} vs ${plain}`);
});
