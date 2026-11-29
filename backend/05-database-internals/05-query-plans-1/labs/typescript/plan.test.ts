// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { plan, show } from "./plan.ts";

const db = new pg.Client();
const report = `SELECT o.dish, count(*) AS plates, sum(m.price_kobo) AS kobo
  FROM orders o JOIN menu m ON m.dish = o.dish
  WHERE o.created_at >= '2026-12-01 00:00Z' AND o.created_at < '2026-12-02 00:00Z'
  GROUP BY o.dish`;

before(async () => {
  await db.connect();
  for (const file of ["seed.sql", "menu.sql"]) {
    for (const s of readFileSync(new URL(file, import.meta.url), "utf8").split(";\n")) {
      if (s.replace(/--.*$/gm, "").trim()) await db.query(s);
    }
  }
});
after(() => db.end());

test("a sequential scan's cost is pages + rows × 0.01 + conditions × rows × 0.0025", async () => {
  const p = await plan(db, "SELECT * FROM orders WHERE status = 'pending'");
  assert.deepEqual([p.node, p.on, p.children.length], ["Seq Scan", "orders", 0]);
  assert.equal(p.cost, 1149 * 1.0 + 100_000 * 0.01 + 100_000 * 0.0025); // 2,399
  assert.equal(p.cost, 2399);
  // A guess from statistics that ANALYZE made from a random sample of 30,000 rows; the real answer is 200.
  assert.ok(p.rows > 150 && p.rows < 260, `${p.rows}`);
  const two = await plan(db, "SELECT * FROM orders WHERE created_at >= '2026-12-01 00:00Z' AND created_at < '2026-12-02 00:00Z'");
  assert.equal(two.cost, 1149 + 1000 + 2 * 250); // two conditions to check on every row: 2,649
});

test("the kitchen plan is three steps, read from the bottom up", async () => {
  const p = await plan(db, "SELECT id, dish, created_at FROM orders WHERE status = 'pending' ORDER BY created_at DESC LIMIT 20");
  assert.deepEqual(show(p).map((l) => l.replace(/  cost.*/, "")), ["Limit", "  Sort", "    Seq Scan on orders"]);
  assert.ok(p.cost > p.children[0].children[0].cost, "a parent's cost includes its children's");
});

test("the daily report without an index: a nested loop over a full scan", async () => {
  const p = await plan(db, report);
  assert.deepEqual(show(p).map((l) => l.replace(/  cost.*/, "")),
    ["Aggregate", "  Nested Loop", "    Index Scan on menu_pkey", "    Materialize", "      Seq Scan on orders"]);
  assert.ok(p.cost > 2649 && p.cost < 2800, `${p.cost}`);
  const guess = p.children[0].children[1].children[0].rows; // the real answer is 288
  assert.ok(guess > 250 && guess < 330, `${guess}`);
});

test("with an index on created_at the same report costs about 1% as much", async () => {
  await db.query("CREATE INDEX orders_created_idx ON orders (created_at)");
  await db.query("ANALYZE orders");
  const p = await plan(db, report);
  assert.deepEqual(show(p).map((l) => l.replace(/  cost.*/, "")),
    ["Aggregate", "  Hash Join", "    Index Scan on orders_created_idx", "    Hash", "      Seq Scan on menu"]);
  assert.ok(p.cost < 30, `${p.cost}`);
  const rows = await db.query(report);
  assert.equal(rows.rows.reduce((n: number, r: any) => n + Number(r.plates), 0), 288);
});

