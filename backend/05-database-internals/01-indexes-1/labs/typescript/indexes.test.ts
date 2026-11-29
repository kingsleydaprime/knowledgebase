// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { explain } from "./explain.ts";

const db = new pg.Client();
const byPhone = "SELECT * FROM orders WHERE phone = $1";

before(async () => {
  await db.connect();
  for (const s of readFileSync(new URL("seed.sql", import.meta.url), "utf8").split(";\n")) {
    if (s.replace(/--.*$/gm, "").trim()) await db.query(s); // one at a time: VACUUM can't run in a batch
  }
});
after(() => db.end());

test("without an index, finding one customer's orders reads the whole table", async () => {
  const { rows } = await db.query("SELECT pg_relation_size('orders') / 8192 AS pages");
  const plan = await explain(db, byPhone, ["08000000042"]);
  assert.equal(plan.node, "Seq Scan");
  assert.equal(plan.rows, 5);
  assert.equal(plan.pages, Number(rows[0].pages)); // every page of the table
  assert.equal(plan.pages, 1149);
});

test("with an index, the same question reads a handful of pages", async () => {
  await db.query("CREATE INDEX orders_phone_idx ON orders (phone)");
  await db.query("ANALYZE orders");
  const plan = await explain(db, byPhone, ["08000000042"]);
  assert.deepEqual([plan.node, plan.rows, plan.pages], ["Bitmap Heap Scan", 5, 7]);
  // 2 of the 7 pages are the index (its root and one leaf); the other 5 are table pages, one per order,
  // because one customer's orders were placed 20,000 orders apart and sit on different pages.
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${byPhone}`, ["08000000042"]);
  const child = rows[0]["QUERY PLAN"][0].Plan.Plans[0];
  assert.deepEqual([child["Node Type"], child["Index Name"], child["Shared Hit Blocks"] + child["Shared Read Blocks"]],
    ["Bitmap Index Scan", "orders_phone_idx", 2]);
  await db.query("CREATE EXTENSION pageinspect");
  const meta = await db.query("SELECT level FROM bt_metap('orders_phone_idx')");
  assert.equal(meta.rows[0].level, "1"); // level 1 = a root above the leaves: two steps down
  const size = await db.query("SELECT pg_relation_size('orders_phone_idx') / 8192 AS pages");
  console.log("index pages:", size.rows[0].pages);
});

test("the primary key is an index too", async () => {
  const plan = await explain(db, "SELECT * FROM orders WHERE id = $1", [424]);
  assert.deepEqual([plan.node, plan.index, plan.rows], ["Index Scan", "orders_pkey", 1]);

});
