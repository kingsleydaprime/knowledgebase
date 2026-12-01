// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { handleWebhook, reconcile, signEvent, type ProviderEvent } from "./payments.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("payments.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
const SECRET = "whsec_lab_only";
beforeEach(() => db.query(`DROP TABLE IF EXISTS ledger, provider_events, payments; ${schema}`));
after(() => db.end());

let n = 0;
const event = (type: ProviderEvent["type"], ref: string, amount = 3000): [string, string] => {
  const body = JSON.stringify({ id: `evt_${++n}`, type, ref, amount_kobo: amount });
  return [body, signEvent(body, SECRET)];
};
const send = ([body, sig]: [string, string]) => handleWebhook(db, body, sig, SECRET);
const newPayment = (ref: string, amount = 3000) => db.query("INSERT INTO payments (ref, order_id, amount_kobo) VALUES ($1, 1, $2)", [ref, amount]);
const status = async (ref: string) => (await db.query("SELECT status FROM payments WHERE ref = $1", [ref])).rows[0].status;
const ledgerSum = async () => Number((await db.query("SELECT coalesce(sum(amount_kobo), 0) AS s FROM ledger")).rows[0].s);
const balance = async (a: string) => Number((await db.query("SELECT coalesce(sum(amount_kobo), 0) AS s FROM ledger WHERE account = $1", [a])).rows[0].s);

test("a webhook with a bad signature is refused before anything is read", async () => {
  await newPayment("pay_1");
  const [body] = event("captured", "pay_1");
  report(`forged webhook: ${await handleWebhook(db, body, "0".repeat(64), SECRET)}; status ${await status("pay_1")}`);
  assert.equal(await status("pay_1"), "created");
});

test("the same webhook delivered twice moves the money once", async () => {
  await newPayment("pay_2");
  const captured = event("captured", "pay_2");
  const results = [await send(event("authorized", "pay_2")), await send(captured), await send(captured)];
  report(`authorized, captured, captured again: ${results.join("; ")}; revenue ${await balance("mama_put_revenue")}, fees ${await balance("provider_fees")}`);
  assert.equal(results[2], "skipped: already applied");
  assert.equal(await balance("mama_put_revenue"), 2955);
  assert.equal(await balance("provider_fees"), 45);
});

test("webhooks out of order: a late 'authorized' after 'captured' doesn't move the payment back", async () => {
  await newPayment("pay_3");
  const results = [await send(event("captured", "pay_3")), await send(event("authorized", "pay_3"))];
  report(`captured, then authorized: ${results.join("; ")}; final status ${await status("pay_3")}`);
  assert.equal(await status("pay_3"), "captured");
});

test("after 100 payments, some refunded, some failed, the ledger adds up to zero and every movement balances", async () => {
  for (let i = 0; i < 100; i++) {
    const ref = `pay_m${i}`;
    await newPayment(ref, 1000 + 37 * i);
    if (i % 10 === 9) { await send(event("failed", ref)); continue; }
    await send(event("authorized", ref));
    await send(event("captured", ref));
    if (i % 7 === 0) await send(event("refunded", ref));
  }
  const unbalanced = (await db.query("SELECT txn FROM ledger GROUP BY txn HAVING sum(amount_kobo) <> 0")).rows.length;
  report(`ledger total ${await ledgerSum()}, unbalanced movements ${unbalanced}; revenue ${await balance("mama_put_revenue")}, fees ${await balance("provider_fees")}, customers ${await balance("customer_card")}`);
  assert.equal(await ledgerSum(), 0);
  assert.equal(unbalanced, 0);
});

test("reconciling with the provider's report finds a missed webhook and a wrong amount", async () => {
  for (const ref of ["pay_a", "pay_b", "pay_c"]) { await newPayment(ref); await send(event("captured", ref)); }
  await newPayment("pay_d");                                   // its "captured" webhook never arrived
  const providerReport = [{ ref: "pay_a", amount_kobo: 3000 }, { ref: "pay_b", amount_kobo: 3500 },
                          { ref: "pay_c", amount_kobo: 3000 }, { ref: "pay_d", amount_kobo: 3000 }];
  const problems = await reconcile(db, providerReport);
  report(`reconciliation: ${problems.join(" | ")}`);
  assert.equal(problems.length, 2);
  assert.ok(problems.some((p) => p.startsWith("pay_b: amount")));
  assert.ok(problems.some((p) => p.startsWith("pay_d: captured at the provider")));
});
