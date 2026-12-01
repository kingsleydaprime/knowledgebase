// Run through ../shared/with-postgres.sh.
import { after, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { awardNaive, awardOnce, phone, statusInSequence, statusNaive, upcast, type Event } from "./consumers.ts";

const db = new pg.Pool({ max: 10 });
const schema = readFileSync(new URL("consumers.sql", import.meta.url), "utf8");
const report = (s: string) => console.log(`  # ${s}`);
beforeEach(() => db.query(`DROP TABLE IF EXISTS loyalty_points, processed, order_status; ${schema}`));
after(() => db.end());

const placed = (id: number, p: string): Event =>
  ({ id, type: "order_placed", version: 2, data: { order: id, customer: { phone: p }, total: { amount: 300000, currency: "NGN" } } });
const points = async (p: string) => (await db.query("SELECT points FROM loyalty_points WHERE phone = $1", [p])).rows[0]?.points ?? 0;
const status = async (o: number) => (await db.query("SELECT status FROM order_status WHERE order_id = $1", [o])).rows[0]?.status;

test("one order's event delivered twice: the naive subscriber gives 20 points, the idempotent one 10", async () => {
  const e = placed(1, "08011111111");
  await awardNaive(db, e); await awardNaive(db, e);
  const naive = await points("08011111111");
  const e2 = placed(2, "08022222222");
  await awardOnce(db, e2); await awardOnce(db, e2);
  const once = await points("08022222222");
  report(`delivered twice: naive ${naive} points, idempotent ${once}`);
  assert.equal(naive, 20);
  assert.equal(once, 10);
});

test("two deliveries at the same moment still give 10", async () => {
  const e = placed(3, "08033333333");
  await Promise.all([awardOnce(db, e), awardOnce(db, e)].map((p) => p.catch(() => {})));
  assert.equal(await points("08033333333"), 10);
});

test("an order's events out of order: the naive page goes back to 'cooking'; the sequenced one stays 'delivered'", async () => {
  const ev = (status: string, seq: number): Event => ({ id: seq, type: "order_status", version: 1, data: { order: 9, status, seq } });
  const arrival = [ev("placed", 1), ev("delivered", 3), ev("cooking", 2)];   // cooking arrived late
  for (const e of arrival) await statusNaive(db, e);
  const naive = await status(9);
  await db.query("TRUNCATE order_status");
  for (const e of arrival) await statusInSequence(db, e);
  const inSeq = await status(9);
  report(`arrived placed, delivered, cooking: naive shows '${naive}', in sequence shows '${inSeq}'`);
  assert.equal(naive, "cooking");
  assert.equal(inSeq, "delivered");
});

test("a version 1 event breaks a subscriber written for version 2, unless it's upcast first", async () => {
  const old: Event = { id: 4, type: "order_placed", version: 1, data: { order: 4, phone: "08044444444", total_kobo: 300000 } };
  assert.throws(() => phone(old), TypeError);
  await awardOnce(db, upcast(old));
  report(`v1 event without upcast: TypeError; with upcast: ${await points("08044444444")} points`);
  assert.equal(await points("08044444444"), 10);
  assert.deepEqual(upcast(old).data, placed(4, "08044444444").data);
});
