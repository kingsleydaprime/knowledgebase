// Run through ../shared/with-postgres.sh. `report` runs the report; `till` is the other connection.
import { after, before, beforeEach, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { dailyReport } from "./report.ts";

const report = new pg.Client();
const till = new pg.Client();
const setup = readFileSync(new URL("till.sql", import.meta.url), "utf8");
let next = 41;
const pay = (kobo: number) => async () => { await till.query("INSERT INTO payments VALUES ($1, $2)", [next++, kobo]); };

before(async () => { await report.connect(); await till.connect(); });
beforeEach(async () => { next = 41; await till.query("DROP TABLE IF EXISTS payments"); await till.query(setup); });
after(async () => { await report.end(); await till.end(); });

test("Read Committed: each query sees what was committed when it started, so the report mixes two moments", async () => {
  const r = await dailyReport(report, "READ COMMITTED", pay(5_000_000)); // a ₦50,000 party order lands mid-report
  assert.deepEqual(r, { total: 10_000_000, count: 41, average: 10_000_000 / 41 });
  // The average is wrong both ways: 40 payments of ₦2,500 is an average of 250,000 kobo, not 243,902.
  assert.equal(Math.round(r.average), 243_902);
});

test("Repeatable Read: the whole report sees one snapshot, taken at its first query", async () => {
  const r = await dailyReport(report, "REPEATABLE READ", pay(5_000_000));
  assert.deepEqual(r, { total: 10_000_000, count: 40, average: 250_000 });
  const after = await till.query("SELECT count(*)::int AS n FROM payments");
  assert.equal(after.rows[0].n, 41, "the payment was saved; the report just didn't see it");
});

test("no level in PostgreSQL shows another transaction's uncommitted change", async () => {
  await till.query("BEGIN");
  await till.query("INSERT INTO payments VALUES (99, 100000)");
  await report.query("BEGIN ISOLATION LEVEL READ UNCOMMITTED"); // accepted, but behaves as Read Committed
  const { rows } = await report.query("SELECT count(*)::int AS n FROM payments");
  assert.equal(rows[0].n, 40);
  await report.query("COMMIT");
  await till.query("ROLLBACK");
});

test("Repeatable Read refuses to update a row someone changed after its snapshot", async () => {
  await report.query("BEGIN ISOLATION LEVEL REPEATABLE READ");
  await report.query("SELECT sum(kobo) FROM payments"); // snapshot taken here
  await till.query("UPDATE payments SET kobo = 300000 WHERE order_id = 1"); // committed straight away
  await assert.rejects(report.query("UPDATE payments SET kobo = kobo + 1 WHERE order_id = 1"),
    (e: any) => e.code === "40001" && /could not serialize access due to concurrent update/.test(e.message));
  await report.query("ROLLBACK");
});
