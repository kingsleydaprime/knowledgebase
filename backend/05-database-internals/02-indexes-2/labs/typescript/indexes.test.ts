// Run through ../shared/with-postgres.sh, which starts a throwaway PostgreSQL and sets PGHOST and friends.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pg from "pg";
import { explain } from "./explain.ts";

const db = new pg.Client();
const kitchen = "SELECT id, dish, created_at FROM orders WHERE status = 'pending' ORDER BY created_at DESC LIMIT 20";
const oneDay = "SELECT id FROM orders WHERE created_at >= '2026-12-01' AND created_at < '2026-12-02'";

async function sql(text: string) {
  await db.query(text);
  await db.query("ANALYZE orders"); // fresh statistics, so the planner sees the new index's table as it is
}

before(async () => {
  await db.connect();
  for (const s of readFileSync(new URL("seed.sql", import.meta.url), "utf8").split(";\n")) {
    if (s.replace(/--.*$/gm, "").trim()) await db.query(s);
  }
});
after(() => db.end());

test("kitchen screen with no index: read all 100,000, sort, keep 20", async () => {
  assert.deepEqual(await explain(db, kitchen), { steps: ["Limit", "Sort", "Seq Scan"], scanned: 200, rows: 20, pages: 1149 });
});

test("an index on status alone finds the 200 pending, then still sorts them", async () => {
  await sql("CREATE INDEX orders_status_idx ON orders (status)");
  const p = await explain(db, kitchen);
  assert.deepEqual([p.steps, p.scanned, p.rows], [["Limit", "Sort", "Index Scan on orders_status_idx"], 200, 20]);
  await db.query("DROP INDEX orders_status_idx");
});

test("an index on (status, created_at) hands back the newest 20 already in order", async () => {
  await sql("CREATE INDEX orders_kitchen_idx ON orders (status, created_at)");
  const p = await explain(db, kitchen);
  assert.deepEqual(p, { steps: ["Limit", "Index Scan Backward on orders_kitchen_idx"], scanned: 20, rows: 20, pages: 4 });
});

test("the second column alone: Postgres 18 skips through the 2 statuses", async () => {
  const p = await explain(db, oneDay);
  assert.deepEqual([p.steps, p.rows], [["Index Scan on orders_kitchen_idx"], 288]); // 24 hours × 12 orders an hour
});

test("the second column alone, behind a first column with 20,000 values: no help", async () => {
  await db.query("DROP INDEX orders_kitchen_idx");
  await sql("CREATE INDEX orders_phone_time_idx ON orders (phone, created_at)");
  const p = await explain(db, oneDay);
  assert.deepEqual([p.steps, p.rows, p.pages], [["Seq Scan"], 288, 1149]);
  await db.query("DROP INDEX orders_phone_time_idx");
  await sql("CREATE INDEX orders_kitchen_idx ON orders (status, created_at)");
});

test("a function on the column hides the index; an index on the function finds it", async () => {
  await sql("CREATE INDEX orders_email_idx ON orders (email)");
  const q = "SELECT id FROM orders WHERE lower(email) = 'customer42@mail.ng'";
  assert.deepEqual((await explain(db, q)).steps, ["Seq Scan"]);
  await db.query("DROP INDEX orders_email_idx");
  await sql("CREATE INDEX orders_email_lower_idx ON orders (lower(email))");
  const p = await explain(db, q);
  assert.deepEqual([p.steps, p.rows], [["Bitmap Heap Scan", "Bitmap Index Scan on orders_email_lower_idx"], 5]);
});

test("your turn: one customer's orders newest first", async () => {
  await sql("CREATE INDEX orders_phone_time_idx ON orders (phone, created_at)");
  const latest = "SELECT * FROM orders WHERE phone = $1 ORDER BY created_at DESC LIMIT 10";
  // 5 orders: sorting 5 rows costs nothing, so the planner gathers them and sorts.
  const few = await explain(db, latest, ["08000000042"]);
  assert.deepEqual([few.steps, few.rows],
    [["Limit", "Sort", "Bitmap Heap Scan", "Bitmap Index Scan on orders_phone_time_idx"], 5]);
  // A regular with 2,000 orders: now reading the index backwards and stopping at 10 wins.
  await sql(`INSERT INTO orders SELECT 200000 + i, '08099999999', 'Regular@Mail.ng', 'jollof', 'paid',
             timestamptz '2026-01-01 00:00Z' + i * interval '3 hours' FROM generate_series(1, 2000) AS i`);
  const many = await explain(db, latest, ["08099999999"]);
  assert.deepEqual([many.steps, many.scanned], [["Limit", "Index Scan Backward on orders_phone_time_idx"], 10]);
  // The phone-only lookup from Indexes 1 is served by the same index: phone is its leading column.
  const byPhone = await explain(db, "SELECT * FROM orders WHERE phone = $1", ["08000000042"]);
  assert.ok(byPhone.steps.some((s) => s.includes("orders_phone_time_idx")), byPhone.steps.join());
  await db.query("DELETE FROM orders WHERE id > 200000");
  await db.query("DROP INDEX orders_phone_time_idx");
});

async function walBytes(text: string): Promise<number> {
  const before = (await db.query("SELECT pg_current_wal_insert_lsn() AS l")).rows[0].l;
  await db.query(text);
  const { rows } = await db.query("SELECT pg_wal_lsn_diff(pg_current_wal_insert_lsn(), $1) AS d", [before]);
  return Number(rows[0].d);
}

test("every index makes every insert write more", async () => {
  await db.query("CREATE TABLE one_index (LIKE orders)");
  await db.query("ALTER TABLE one_index ADD PRIMARY KEY (id)");
  await db.query("CREATE TABLE five_indexes (LIKE orders)");
  await db.query("ALTER TABLE five_indexes ADD PRIMARY KEY (id)");
  for (const cols of ["phone", "status, created_at", "lower(email)", "dish"]) {
    await db.query(`CREATE INDEX ON five_indexes (${cols})`);
  }
  const copy = (t: string) => `INSERT INTO ${t} SELECT * FROM orders WHERE id <= 1000`;
  const one = await walBytes(copy("one_index"));
  const five = await walBytes(copy("five_indexes"));
  assert.ok(five / one > 2 && five / one < 3.5, `ratio ${five / one}`);
  console.log(`1,000 inserts: ${one} bytes of WAL with 1 index, ${five} with 5 (${(five / one).toFixed(1)}×)`);
});

test("an index nobody uses shows 0 scans", async () => {
  await sql("CREATE INDEX orders_dish_idx ON orders (dish)");
  await db.query(kitchen);
  await db.query("SELECT * FROM orders WHERE id = 7");
  await db.query("SELECT pg_stat_force_next_flush()");
  await new Promise((r) => setTimeout(r, 1100)); // statistics are sent at most once a second
  const { rows } = await db.query(
    "SELECT indexrelname AS name, idx_scan::int AS scans FROM pg_stat_user_indexes WHERE relname = 'orders' ORDER BY 1");
  const scans = Object.fromEntries(rows.map((r) => [r.name, r.scans]));
  assert.equal(scans.orders_dish_idx, 0);
  assert.ok(scans.orders_kitchen_idx > 0 && scans.orders_pkey > 0);
});
