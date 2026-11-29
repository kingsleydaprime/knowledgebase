// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { explainAnalyze, worstGuess } from "./analyze.ts";

const db = new pg.Client();
const refunds = `SELECT sum(p.kobo) FROM orders o JOIN payments p ON p.order_id = o.id WHERE o.status = 'refunded'`;

before(async () => {
  await db.connect();
  for (const file of ["seed.sql", "payments.sql"]) {
    for (const s of readFileSync(new URL(file, import.meta.url), "utf8").split(";\n")) {
      if (s.replace(/--.*$/gm, "").trim()) await db.query(s);
    }
  }
  // Overnight, a third of the paid orders are refunded. Nobody runs ANALYZE (the lab turns autovacuum off).
  await db.query("UPDATE orders SET status = 'refunded' WHERE id % 3 = 0 AND status = 'paid'");
});
after(() => db.end());

const REFUNDED = 33_266; // multiples of 3 up to 99,800

test("stale statistics: the planner expects 1 refund and loops 33,266 times", async () => {
  const { top } = await explainAnalyze(db, refunds);
  const join = top.children[0];
  assert.equal(join.node, "Nested Loop");
  const [outer, inner] = join.children;
  assert.deepEqual([outer.on, outer.guess, outer.actual], ["orders_status_idx", 1, REFUNDED]);
  assert.deepEqual([inner.on, inner.loops], ["payments_pkey", REFUNDED]); // one index lookup per refund
  assert.ok(top.pages > 99_000, `${top.pages}`);
  const w = worstGuess(top);
  assert.equal(w.step.on, "orders_status_idx");
  assert.ok(w.off > 30_000);
});

test("after ANALYZE: a good guess and a hash join reading about 1% of the pages", async () => {
  await db.query("ANALYZE orders");
  const { top } = await explainAnalyze(db, refunds);
  assert.equal(top.children[0].node, "Hash Join");
  assert.ok(top.pages < 1_500, `${top.pages}`);
  assert.ok(worstGuess(top).off < 1.2);
  const { rows } = await db.query(refunds);
  assert.equal(Number(rows[0].sum), REFUNDED * 250_000);
});

test("your turn: 10,000 more refunds without ANALYZE: a guess 1.3 times off keeps the same plan", async () => {
  const { rowCount } = await db.query("UPDATE orders SET status = 'refunded' WHERE id <= 15000 AND status = 'paid'");
  assert.equal(rowCount, 10_000);
  const { top } = await explainAnalyze(db, refunds);
  assert.equal(top.children[0].node, "Hash Join");
  const w = worstGuess(top);
  assert.ok(w.off > 1.2 && w.off < 1.5, `${w.off}`);
});
